import tempfile
from pathlib import Path
import unittest
import wave
import threading
import local_voice as v

class VoiceTests(unittest.TestCase):
    def test_model_requires_all_files(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):v.require_model(d)
            for name in v.MODEL_FILES:Path(d,name).touch()
            self.assertEqual(v.require_model(d),Path(d))
    def test_wav(self):
        with wave.open(v.wav_bytes(b'\x00\x00'*1600,16000),'rb') as f:
            self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes()),(1,2,16000,1600))
    def test_silence(self):
        self.assertEqual(v.transcribe(b'\x00\x00'*16000,16000,threading.Event()),'')
    def test_cancel_before_transcribe(self):
        e=threading.Event();e.set()
        with self.assertRaises(RuntimeError):v.transcribe(b'',16000,e)

if __name__=='__main__':unittest.main()
