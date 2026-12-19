"""Local multilingual Whisper. No audio files or remote recognition."""
import io
import os
from pathlib import Path
import queue
import sys
import time
import threading
import wave

MODEL_FILES=('config.json','model.bin','tokenizer.json','vocabulary.txt')
MAX_SECONDS=30
SILENCE_SECONDS=2.0
PARTIAL_SECONDS=2.5

def model_dir():
    root=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
    return root/'voice-model'

def require_model(path=None):
    folder=Path(path) if path is not None else model_dir()
    if not all((folder/name).is_file() for name in MODEL_FILES):
        raise RuntimeError('Не найдены файлы Whisper. Распакуй весь архив рядом с SkyAgent.exe, включая voice-model.')
    return folder

def engine():
    folder=require_model()
    from faster_whisper import WhisperModel
    return WhisperModel(str(folder),device='cpu',compute_type='int8',cpu_threads=4,num_workers=1,local_files_only=True)

def wav_bytes(data,rate):
    out=io.BytesIO()
    with wave.open(out,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(data)
    out.seek(0)
    return out

def input_devices():
    import sounddevice as sd
    return [(i,str(d['name'])) for i,d in enumerate(sd.query_devices()) if d['max_input_channels']>0]

def device_options():
    import sounddevice as sd
    hosts=sd.query_hostapis()
    return [(i,str(d['name']),str(hosts[d['hostapi']]['name'])) for i,d in enumerate(sd.query_devices()) if d['max_input_channels']>0]

def resolve_device(saved,options):
    if not saved:return None
    if not isinstance(saved,dict):raise RuntimeError('Некорректная настройка микрофона.')
    hits=[i for i,name,host in options if name==saved.get('name') and host==saved.get('host')]
    if len(hits)==1:return hits[0]
    if saved.get('index') in hits:return saved['index']
    raise RuntimeError('Сохранённый микрофон отсутствует. Выбери устройство в настройках голоса.')

class SilenceDetector:
    def __init__(self,threshold=.012,pause=SILENCE_SECONDS):
        self.threshold=threshold;self.pause=pause;self.heard=False;self.quiet=0.;self.voiced=0.
    def update(self,rms,duration):
        if rms>=self.threshold:
            self.voiced+=duration;self.quiet=0.
            if self.voiced>=.2:self.heard=True
        else:
            self.quiet+=duration
            if not self.heard:self.voiced=0.
        return self.heard and self.quiet>=self.pause

def record(cancel,finish,seconds=MAX_SECONDS,device=None,on_level=None,on_partial=None,auto_end=False):
    import sounddevice as sd
    if cancel.is_set():raise RuntimeError('Запись отменена.')
    info=sd.query_devices(device,kind='input')
    rate=int(info['default_samplerate'])
    try:sd.check_input_settings(device=device,channels=1,dtype='int16',samplerate=rate)
    except Exception:
        rate=16000
        try:sd.check_input_settings(device=device,channels=1,dtype='int16',samplerate=rate)
        except Exception as e:raise RuntimeError('Микрофон не поддерживает выбранный формат. Выбери другое устройство: '+str(e)) from e
    blocks=queue.Queue(maxsize=128)
    errors=[]
    def callback(data,frames,timing,status):
        if status:errors.append(str(status))
        try:blocks.put_nowait(bytes(data))
        except queue.Full:errors.append('Переполнение буфера')
    chunks=[]
    detector=SilenceDetector();samples=0;last_partial=0
    import numpy as np
    with sd.RawInputStream(device=device,samplerate=rate,channels=1,dtype='int16',blocksize=max(1,rate//10),callback=callback):
        deadline=time.monotonic()+min(MAX_SECONDS,max(1,seconds))
        while time.monotonic()<deadline and not finish.is_set() and not cancel.is_set():
            try:
                chunk=blocks.get(timeout=.1);chunks.append(chunk)
                x=np.frombuffer(chunk,dtype='<i2').astype(np.float32)/32768
                rms=float(np.sqrt(np.mean(x*x))) if len(x) else 0.
                if on_level:on_level(min(10,round(rms*65)))
                samples+=len(x)
                ended=detector.update(rms,len(x)/rate)
                if on_partial and detector.heard and samples-last_partial>=rate*PARTIAL_SECONDS:
                    last_partial=samples;on_partial(b''.join(chunks),rate)
                if auto_end and ended:break
                if auto_end and not detector.heard and samples>=rate*8:break
            except queue.Empty:pass
    if cancel.is_set():raise RuntimeError('Запись отменена.')
    while not blocks.empty():chunks.append(blocks.get_nowait())
    if errors:raise RuntimeError('Ошибка микрофона: '+errors[0])
    return b''.join(chunks),rate

def resample_pcm(pcm,rate):
    import numpy as np
    if rate<=0:raise ValueError('Некорректная частота микрофона.')
    if rate==16000:return np.ascontiguousarray(pcm,dtype=np.float32)
    from scipy.signal import resample_poly
    from math import gcd
    factor=gcd(int(rate),16000)
    return np.ascontiguousarray(resample_poly(pcm,16000//factor,int(rate)//factor),dtype=np.float32)

def transcribe(data,rate,cancel,model=None):
    import numpy as np
    if cancel.is_set():raise RuntimeError('Распознавание отменено.')
    pcm=np.frombuffer(data,dtype='<i2').astype(np.float32)/32768
    if len(pcm)<rate//3 or float(np.sqrt(np.mean(pcm**2)))<.002:return ''
    if model is None:model=engine()
    if cancel.is_set():raise RuntimeError('Распознавание отменено.')
    parts,_=model.transcribe(resample_pcm(pcm,rate),language='ru',task='transcribe',beam_size=1,vad_filter=True,condition_on_previous_text=False)
    texts=[]
    for part in parts:
        if cancel.is_set():raise RuntimeError('Распознавание отменено.')
        texts.append(part.text.strip())
    return ' '.join(texts).strip()[:4000]

def listen(cancel,finish,on_phase,device=None,on_level=None):
    require_model()
    try:data,rate=record(cancel,finish,device=device,on_level=on_level)
    except Exception as e:raise RuntimeError('Ошибка записи: '+str(e)+' · Проверь разрешение на микрофон и устройство ввода Windows.') from e
    if cancel.is_set():raise RuntimeError('Запись отменена.')
    on_phase()
    return transcribe(data,rate,cancel)

def listen_live(cancel,finish,on_phase,device=None,on_level=None,on_text=None):
    require_model()
    pending=queue.Queue(maxsize=1)
    def offer(item):
        try:pending.put_nowait(item)
        except queue.Full:
            try:pending.get_nowait()
            except queue.Empty:pass
            pending.put_nowait(item)
    def capture():
        try:
            audio,rate=record(cancel,finish,device=device,on_level=on_level,
                              on_partial=lambda data,hz:offer(('partial',data,hz)),auto_end=True)
            if cancel.is_set():raise RuntimeError('Запись отменена.')
            on_phase();offer(('final',audio,rate))
        except Exception as e:offer(('error',str(e),0))
    t=threading.Thread(target=capture,daemon=True);t.start()
    model=None
    try:
        while True:
            kind,data,rate=pending.get()
            if cancel.is_set():raise RuntimeError('Запись отменена.')
            if kind=='error':raise RuntimeError('Ошибка записи: '+data)
            if model is None:
                import numpy as np
                x=np.frombuffer(data,dtype='<i2').astype(np.float32)/32768
                if len(x)<rate//3 or float(np.sqrt(np.mean(x*x)))<.002:
                    if kind=='final':return ''
                    continue
                model=engine()
            text=transcribe(data,rate,cancel,model=model)
            if kind=='final':return text
            if text and on_text and not cancel.is_set():on_text(text)
    finally:
        finish.set();t.join()

def self_test():
    """Frozen smoke check without accessing a real microphone."""
    import sounddevice
    import numpy as np
    model=engine()
    audio=resample_pcm(np.zeros(48000,dtype=np.float32),48000)
    if len(audio)!=16000:raise RuntimeError('Ошибка преобразования частоты записи.')
    parts,_=model.transcribe(audio,language='ru',beam_size=1,vad_filter=True)
    list(parts)
    return 'Whisper CPU, model, VAD and PortAudio import OK'
