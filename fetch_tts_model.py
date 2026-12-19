"""Fetch the official converted Russian voice; reject unsafe archive paths."""
from pathlib import Path
import tarfile
import tempfile
import urllib.request
import shutil

URL='https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-ru_RU-dmitri-medium.tar.bz2'
root=Path('dist/tts-model')
root.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    archive=Path(d)/'voice.tar.bz2'
    with urllib.request.urlopen(URL,timeout=120) as response,archive.open('wb') as out:
        shutil.copyfileobj(response,out)
    with tarfile.open(archive,'r:bz2') as tar:
        tar.extractall(root,filter='data')
folder=root/'vits-piper-ru_RU-dmitri-medium'
for name in ('ru_RU-dmitri-medium.onnx','tokens.txt','espeak-ng-data'):
    if not (folder/name).exists():raise RuntimeError('Missing voice asset: '+name)
(root/'SOURCE.txt').write_text(URL+'\nUpstream model card: https://huggingface.co/rhasspy/piper-voices/blob/main/ru/ru_RU/dmitri/medium/MODEL_CARD\nEngine: https://github.com/k2-fsa/sherpa-onnx\n',encoding='utf-8')
