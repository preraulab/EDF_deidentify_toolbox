import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Functions' / 'python'))
from EDFdeidentify_function import edf_deidentify


class TestBdfGuard(unittest.TestCase):
    def test_bdf_is_rejected_before_copy_or_overwrite(self):
        for suffix in ('.bdf', '.edf'):
            for overwrite in (False, True):
                with self.subTest(suffix=suffix, overwrite=overwrite), tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / ('recording' + suffix)
                    original = b'\xffBIOSEMI' + bytes(504)
                    path.write_bytes(original)
                    with self.assertRaisesRegex(ValueError, 'BDF'):
                        edf_deidentify(str(path), overwrite=overwrite)
                    self.assertEqual(path.read_bytes(), original)
                    self.assertEqual(list(Path(tmp).iterdir()), [path])

    def test_edf_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'recording.edf'
            original = b'0       ' + b' ' * 160 + b'02.02.02' + bytes(336)
            path.write_bytes(original)
            edf_deidentify(str(path))
            result = (Path(tmp) / 'recording_deidentified.edf').read_bytes()
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(result[:8], original[:8])
            self.assertEqual(result[168:176], b'01.01.01')
            self.assertEqual(result[176:], original[176:])
