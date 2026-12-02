import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import finance_stickman_renderer as renderer

class FinanceStickmanTests(unittest.TestCase):
    def test_classifies_eyewear_and_price(self):
        self.assertEqual(renderer.classify_scene("Las gafas y las monturas"), "glasses")
        self.assertEqual(renderer.classify_scene("El precio no equivale al coste"), "price")

    def test_classifies_ownership_and_supply_chain(self):
        self.assertEqual(renderer.classify_scene("La marca pertenece al mismo grupo"), "brands")
        self.assertEqual(renderer.classify_scene("La cadena de suministro"), "supply")

    def test_draws_consistent_2d_scene(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"scene.png"
            renderer.draw_scene(path,0,1,"glasses","La industria de las gafas")
            self.assertTrue(path.is_file())
            try:
                from PIL import Image
            except ImportError:
                self.skipTest("Pillow is installed only in the full renderer test workflow")
            with Image.open(path) as im:
                self.assertEqual(im.size,(1920,1080))

if __name__ == "__main__":
    unittest.main()
