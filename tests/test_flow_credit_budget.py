import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "flow_credit_budget.py"
SPEC = importlib.util.spec_from_file_location("flow_credit_budget", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class FlowCreditBudgetTests(unittest.TestCase):
    def test_lite_cost_is_ten_credits_for_non_ultra(self):
        self.assertEqual(MODULE.generation_cost("veo31_lite", 8, "720p"), 10)

    def test_omni_flash_12_costs(self):
        self.assertEqual(MODULE.generation_cost("omni_flash_1_2", 8, "360p"), 8)
        self.assertEqual(MODULE.generation_cost("omni_flash_1_2", 8, "720p"), 24)
        self.assertEqual(MODULE.generation_cost("omni_flash_1_2", 12, "720p"), 42)

    def test_rejects_lite_wrong_duration_or_resolution(self):
        with self.assertRaises(ValueError):
            MODULE.generation_cost("veo31_lite", 10, "720p")
        with self.assertRaises(ValueError):
            MODULE.generation_cost("veo31_lite", 8, "360p")

    def test_ten_lite_generations_fit_100_credit_episode_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.csv"
            rows = ["clip_id,model,duration_seconds,resolution,generations"]
            rows += [f"clip{i},veo31_lite,8,720p,1" for i in range(10)]
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            result = MODULE.estimate(path, 100, 1000)
            self.assertEqual(result["planned_credits"], 100)
            self.assertTrue(result["episode_budget_ok"])
            self.assertEqual(result["estimated_videos_per_month_at_this_plan"], 10)

    def test_budget_overrun_is_detectable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.csv"
            path.write_text(
                "clip_id,model,duration_seconds,resolution,generations\n"
                "clip1,veo31_lite,8,720p,11\n",
                encoding="utf-8",
            )
            result = MODULE.estimate(path, 100, 1000)
            self.assertFalse(result["episode_budget_ok"])


if __name__ == "__main__":
    unittest.main()
