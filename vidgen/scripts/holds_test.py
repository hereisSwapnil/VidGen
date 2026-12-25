import tempfile
import unittest
import wave
from pathlib import Path
from holds import edit


class PauseTests(unittest.TestCase):
    def test_original_positions_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/'src.wav', Path(d)/'out.wav'
            with wave.open(str(src),'wb') as f:
                f.setparams((2,2,48000,0,'NONE',''))
                f.writeframes(bytes(48000*4))
            edit(src,[(.2,1),(.8,.5)],out)
            with wave.open(str(out)) as f:
                self.assertEqual(f.getnframes(),120000)
            with self.assertRaises(FileExistsError):
                edit(src,[],out)

    def test_no_cut_in_loud_audio(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/'src.wav', Path(d)/'out.wav'
            with wave.open(str(src),'wb') as f:
                f.setparams((1,2,48000,0,'NONE',''))
                f.writeframes(b'\x11\x11'*48000)
            with self.assertRaises(ValueError):
                edit(src,[(.2,.1)],out)
            self.assertFalse(out.exists())
