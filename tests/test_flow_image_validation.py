import csv
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.flow_image_validation import validate_images


class FlowImageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = self.root / "scene_manifest.csv"
        self.images = self.root / "images"
        self.images.mkdir()
        with self.manifest.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["scene_id", "filename"])
            writer.writeheader()
            writer.writerows([{"scene_id": "001", "filename": "001_factory"},
                             {"scene_id": "002", "filename": "002_market"}])
        Image.new("RGB", (1920, 1080), "white").save(self.images / "001_factory.png")
        Image.new("RGB", (1920, 1080), "black").save(self.images / "002_market.png")

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_images_pass_and_create_reports(self):
        report = self.root / "report.md"
        result = validate_images(self.manifest, self.images, report)
        self.assertTrue(result["passed"])
        self.assertEqual(result["valid_scene_count"], 2)
        self.assertTrue(report.is_file())
        self.assertTrue(report.with_suffix(".json").is_file())

    def test_missing_scene_fails(self):
        (self.images / "002_market.png").unlink()
        result = validate_images(self.manifest, self.images, self.root / "report.md")
        self.assertFalse(result["passed"])
        self.assertEqual(result["error_count"], 1)

    def test_wrong_aspect_ratio_fails(self):
        Image.new("RGB", (1000, 1000), "red").save(self.images / "002_market.png")
        result = validate_images(self.manifest, self.images, self.root / "report.md")
        self.assertFalse(result["passed"])
        self.assertTrue(any("ratio" in i["message"] for i in result["issues"]))

    def test_identical_image_bytes_fails(self):
        (self.images / "002_market.png").write_bytes((self.images / "001_factory.png").read_bytes())
        result = validate_images(self.manifest, self.images, self.root / "report.md")
        self.assertFalse(result["passed"])
        self.assertTrue(any("byte-identical" in i["message"] for i in result["issues"]))


if __name__ == "__main__":
    unittest.main()
