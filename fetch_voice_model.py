from huggingface_hub import snapshot_download
from pathlib import Path
import shutil

root=Path('dist/voice-model')
snapshot_download(repo_id='Systran/faster-whisper-base',
    revision='a80717a3a48b1b28aa687bca146cb7301feae1b1',
    local_dir=str(root),allow_patterns=['config.json','model.bin','tokenizer.json','vocabulary.txt','README.md'],
    token=False)
shutil.rmtree(root/'.cache',ignore_errors=True)
for name in ('config.json','model.bin','tokenizer.json','vocabulary.txt'):
    if not (root/name).is_file():raise RuntimeError('Missing '+name)
