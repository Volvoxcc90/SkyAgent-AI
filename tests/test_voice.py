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

    def test_resample_48k(self):
        import numpy as np
        result=v.resample_pcm(np.zeros(48000,dtype=np.float32),48000)
        self.assertEqual(result.shape,(16000,))
        self.assertEqual(result.dtype,np.float32)
    def test_direct_pcm_transcription(self):
        import numpy as np
        from unittest.mock import patch,Mock
        model=Mock();model.transcribe.return_value=([Mock(text='Привет')],None)
        pcm=(np.ones(48000,dtype=np.int16)*1000).tobytes()
        with patch.object(v,'engine',return_value=model):
            self.assertEqual(v.transcribe(pcm,48000,threading.Event()),'Привет')
        arg=model.transcribe.call_args.args[0]
        self.assertIsInstance(arg,np.ndarray);self.assertEqual(arg.shape,(16000,))

    def test_pause(self):
        d=v.SilenceDetector()
        self.assertFalse(d.update(0,3))
        self.assertFalse(d.update(.05,.3))
        self.assertFalse(d.update(0,1))
        self.assertTrue(d.update(0,1.1))
    def test_device(self):
        options=[(8,'Mic','WASAPI'),(1,'Mic','MME')]
        self.assertIsNone(v.resolve_device(None,options))
        self.assertEqual(v.resolve_device({'index':2,'name':'Mic','host':'WASAPI'},options),8)
        with self.assertRaises(RuntimeError):v.resolve_device({'name':'missing'},options)

if __name__=='__main__':unittest.main()
