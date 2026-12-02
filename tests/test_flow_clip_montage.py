import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "flow_clip_montage.py"
SPEC = importlib.util.spec_from_file_location("flow_clip_montage", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class FlowClipMontageTests(unittest.TestCase):
    def test_natural_sort_orders_clip_numbers(self):
        names = [Path("C10.mp4"), Path("C2.mp4"), Path("C1.mp4")]
        self.assertEqual([p.name for p in sorted(names, key=MODULE.natural_key)],
                         ["C1.mp4", "C2.mp4", "C10.mp4"])

    def test_build_rejects_missing_clips_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                MODULE.build(root / "missing", root / "voice.mp3", root / "out.mp4")

    def test_build_rejects_missing_narration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clips = root / "clips"
            clips.mkdir()
            with self.assertRaises(FileNotFoundError):
                MODULE.build(clips, root / "missing.mp3", root / "out.mp4")

    def test_sfx_manifest_resolves_relative_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "cash.mp3").write_bytes(b"placeholder")
            manifest = root / "sfx.csv"
            manifest.write_text("file,start_seconds,volume\\ncash.mp3,12.5,0.3\\n", encoding="utf-8")
            entries = MODULE.read_sfx_manifest(manifest)
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["start_seconds"], 12.5)
            self.assertEqual(entries[0]["volume"], 0.3)
            self.assertEqual(entries[0]["path"], (root / "cash.mp3").resolve())

    def test_sfx_manifest_rejects_out_of_range_volume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "cash.mp3").write_bytes(b"placeholder")
            manifest = root / "sfx.csv"
            manifest.write_text("file,start_seconds,volume\\ncash.mp3,0,3\\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.read_sfx_manifest(manifest)

    def test_build_rejects_empty_clips_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clips = root / "clips"
            clips.mkdir()
            voice = root / "voice.mp3"
            voice.write_bytes(b"placeholder")
            with self.assertRaises(ValueError):
                MODULE.build(clips, voice, root / "out.mp4")


if __name__ == "__main__":
    unittest.main()
