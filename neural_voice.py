"""Local neural text-to-speech; no network requests at runtime."""
from pathlib import Path
import sys
import re

def model_dir():
    root=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
    return root/'tts-model'/'vits-piper-ru_RU-dmitri-medium'

def engine(folder=None):
    import sherpa_onnx
    root=Path(folder).resolve() if folder is not None else model_dir()
    model=root/'ru_RU-dmitri-medium.onnx'
    tokens=root/'tokens.txt';data=root/'espeak-ng-data'
    if not model.is_file() or not tokens.is_file() or not data.is_dir():
        raise RuntimeError('Нет модели озвучки. Распакуй архив целиком, включая tts-model.')
    cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=str(model),tokens=str(tokens),data_dir=str(data)),
        num_threads=2,provider='cpu'))
    if not cfg.validate():raise RuntimeError('Некорректная конфигурация нейроголоса.')
    return sherpa_onnx.OfflineTts(cfg)

def sentences(text):
    text=re.sub(r'[*#_]+','',str(text)).strip()
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+',text) if s.strip()]

def speak(text,cancel):
    import sounddevice as sd
    import numpy as np
    if cancel.is_set():return 'Озвучивание отменено.'
    tts=engine()
    for sentence in sentences(text):
        for start in range(0,len(sentence),400):
            if cancel.is_set():return 'Озвучивание отменено.'
            audio=tts.generate(sentence[start:start+400],sid=0,speed=1.0)
            if cancel.is_set():return 'Озвучивание отменено.'
            samples=np.asarray(audio.samples,dtype=np.float32)
            if samples.size==0 or not np.isfinite(samples).all() or not np.any(samples):raise RuntimeError('Нейроголос не сгенерировал звук.')
            with sd.OutputStream(samplerate=audio.sample_rate,channels=1,dtype='float32') as stream:
                for i in range(0,len(samples),2048):
                    if cancel.is_set():stream.abort();return 'Озвучивание отменено.'
                    stream.write(samples[i:i+2048].reshape(-1,1))
    return 'Озвучивание завершено.'

def self_test(folder=None):
    import numpy as np
    from importlib.metadata import version
    installed=version('sherpa-onnx')
    if installed!='1.12.40':raise RuntimeError('Unexpected sherpa-onnx version: '+installed)
    audio=engine(folder).generate('Здравствуйте. Чем могу помочь?',sid=0,speed=1.0)
    samples=np.asarray(audio.samples,dtype=np.float32)
    if len(samples)<1000 or not np.isfinite(samples).all() or not np.any(samples):
        raise RuntimeError(f'Не удалось синтезировать речь: sherpa={installed}, samples={samples.size}, rate={audio.sample_rate}')
    return f'Russian neural TTS CPU synthesis OK: sherpa={installed}, samples={samples.size}, rate={audio.sample_rate}'
