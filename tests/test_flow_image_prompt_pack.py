import json, tempfile, unittest
from pathlib import Path
from scripts.flow_image_prompt_pack import build_prompt, create_pack
class FlowImagePromptPackTests(unittest.TestCase):
    def scene(self,index=1):
        return {"index":index,"start":36,"type":"photo","label":"Factory scene","focus":"factory","excerpt":"A company owns several brands and distributes eyewear."}
    def test_prompt_has_character_lock_and_no_text_rule(self):
        p=build_prompt("Hidden monopolies",self.scene())
        self.assertIn("large white round head",p); self.assertIn("simple blue T-shirt",p)
        self.assertIn("No text, letters",p); self.assertIn("16:9 horizontal",p)
    def test_pack_outputs_prompts_csv_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"storyboard.json"
            source.write_text(json.dumps({"topic":"Test episode","scenes":[self.scene(1),self.scene(2)]}),encoding="utf-8")
            out=root/"pack"; result=create_pack(source,out)
            self.assertEqual(result["scene_count"],2); self.assertTrue((out/"PROMPTS_FLOW.md").is_file())
            self.assertTrue((out/"scene_manifest.csv").is_file()); self.assertEqual(len(list((out/"prompts").glob("*.txt"))),2)
    def test_rejects_more_than_scene_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"storyboard.json"
            source.write_text(json.dumps({"topic":"Test","scenes":[self.scene(i) for i in range(41)]}),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"exceeds max"): create_pack(source,root/"pack",40)
if __name__=="__main__": unittest.main()
