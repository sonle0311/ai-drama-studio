import importlib.util
import shutil
import tempfile
import unittest
import wave
from pathlib import Path


def load_importer():
    path = Path(__file__).resolve().parents[1] / "skills/short-drama-edit/scripts/import_audio.py"
    spec = importlib.util.spec_from_file_location("drama_audio", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(shutil.which("ffprobe"), "Cần ffprobe để đọc âm thanh.")
class VietnameseAudioImportTests(unittest.TestCase):
    def test_reimport_and_conflicting_content(self):
        importer = load_importer()
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder) / "Phim mẫu"
            episode = project / "Tập phim" / "EP001"
            episode.mkdir(parents=True)
            (project / "short-drama.json").write_text("{}")
            src = Path(folder) / "Đêm mưa.wav"
            def write_audio(frames):
                with wave.open(str(src), "wb") as out:
                    out.setparams((1, 2, 8000, 0, "NONE", ""))
                    out.writeframes(b"\0\0" * frames)
            write_audio(800)
            path = importer.import_audio(project, "EP001", "giong-doc", src)
            self.assertEqual((episode / path).read_bytes(), src.read_bytes())
            self.assertEqual(importer.import_audio(project, "EP001", "giong-doc", src), path)
            write_audio(1600)
            with self.assertRaises(ValueError):
                importer.import_audio(project, "EP001", "giong-doc", src)
            music = importer.import_audio(project, "EP001", "nhac", src)
            self.assertNotEqual(path.parent, music.parent)
            self.assertFalse(list(episode.rglob(".nhap-*")))
            src.write_bytes(b"khong-phai-am-thanh")
            with self.assertRaises(ValueError):
                importer.import_audio(project, "EP001", "nhac", src)
            with self.assertRaises(ValueError):
                importer.import_audio(project, "../EP001", "nhac", src)
