"""Local multilingual Whisper. No audio files or remote recognition."""
import io
import os
from pathlib import Path
import queue
import sys
import time
import wave

MODEL_FILES=('config.json','model.bin','tokenizer.json','vocabulary.txt')
MAX_SECONDS=15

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

def record(cancel,finish,seconds=MAX_SECONDS,device=None,on_level=None):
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
    import numpy as np
    with sd.RawInputStream(device=device,samplerate=rate,channels=1,dtype='int16',blocksize=max(1,rate//10),callback=callback):
        deadline=time.monotonic()+min(MAX_SECONDS,max(1,seconds))
        while time.monotonic()<deadline and not finish.is_set() and not cancel.is_set():
            try:
                chunk=blocks.get(timeout=.1);chunks.append(chunk)
                if on_level:
                    x=np.frombuffer(chunk,dtype='<i2').astype(np.float32)/32768
                    level=min(10,round(float(np.sqrt(np.mean(x*x)))*65)) if len(x) else 0
                    on_level(level)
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

def transcribe(data,rate,cancel):
    import numpy as np
    if cancel.is_set():raise RuntimeError('Распознавание отменено.')
    pcm=np.frombuffer(data,dtype='<i2').astype(np.float32)/32768
    if len(pcm)<rate//3 or float(np.sqrt(np.mean(pcm**2)))<.002:return ''
    model=engine()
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
