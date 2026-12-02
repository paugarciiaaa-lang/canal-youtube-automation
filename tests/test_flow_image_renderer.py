import unittest
from pathlib import Path
import tempfile

from scripts.flow_image_renderer import list_images, build_ffmpeg_command


class FlowImageRendererTests(unittest.TestCase):
    def test_lists_supported_images_in_order_and_ignores_other_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "02.webp").write_bytes(b"x")
            (folder / "01.PNG").write_bytes(b"x")
            (folder / "notes.txt").write_text("ignore")
            self.assertEqual([p.name for p in list_images(folder)], ["01.PNG", "02.webp"])

    def test_empty_folder_fails_with_actionable_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Añade las imágenes"):
                list_images(Path(tmp))

    def test_command_keeps_original_audio_and_adds_subtitles(self):
        cmd = build_ffmpeg_command(
            Path("source.mp4"), Path("subs.srt"),
            [Path("one.png"), Path("two.png")], Path("render.mp4"), 120.0
        )
        joined = " ".join(cmd)
        self.assertIn("-map [vout]", joined)
        self.assertIn("-map 0:a:0", joined)
        self.assertIn("subtitles=", joined)
        self.assertIn("concat=n=2", joined)
        self.assertIn("1920x1080", joined)
        self.assertIn("d=1:s=1920x1080", joined)


if __name__ == "__main__":
    unittest.main()
