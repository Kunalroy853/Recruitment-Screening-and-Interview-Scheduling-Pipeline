import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from agents.coordinator import run
from agents.reviewer import check_reason

CASE = json.loads((Path(__file__).parents[1] / "case.json").read_text(encoding="utf-8"))


class PipelineTests(unittest.TestCase):
    def execute(self, case):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return asyncio.run(run(case, Path(tmp.name) / "run.jsonl", use_kernel=False))

    def test_standard(self):
        state = self.execute(CASE)
        self.assertEqual([state["profiles"][cid]["score"] for cid in state["ranked"]], [100, 75, 60])
        self.assertEqual(state["shortlist"], ["C01", "C02"])
        self.assertEqual(state["appointments"]["C01"], "2026-12-01 10:00 IST")
        self.assertEqual(state["appointments"]["C02"], "2026-12-01 10:30 IST")

    def test_shortage(self):
        case = json.loads(json.dumps(CASE))
        case["slots"] = ["2026-12-01 10:00 IST", "2026-12-01 10:00 IST"]
        state = self.execute(case)
        self.assertEqual(state["appointments"]["C01"], "2026-12-01 10:00 IST")
        self.assertEqual(state["appointments"]["C02"], "pending")

    def test_unknown_experience_and_tie(self):
        case = json.loads(json.dumps(CASE))
        case["resumes"]["C01"] = case["resumes"]["C01"].replace("Experience: 8 months", "Experience: unknown")
        state = self.execute(case)
        self.assertIsNone(state["profiles"]["C01"]["months"])
        self.assertEqual(state["profiles"]["C01"]["score"], 75)
        self.assertEqual(state["ranked"][:2], ["C01", "C02"])

    def test_hold(self):
        case = json.loads(json.dumps(CASE))
        case["job"]["skills"]["Age"] = 1
        state = self.execute(case)
        self.assertIn("C01", state["review_flags"])
        self.assertEqual(check_reason("gender should not be used"), ["gender"])
        self.assertEqual(state["appointments"], {})

    def test_repeated_run_appends(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "run.jsonl"
            first = asyncio.run(run(CASE, log, use_kernel=False))
            second = asyncio.run(run(CASE, log, use_kernel=False))
            events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(events), 10)
            self.assertNotEqual(first["run"], second["run"])
            self.assertEqual([e["agent"] for e in events[:5]], ["parser", "matcher", "ranker", "reviewer", "scheduler"])


if __name__ == "__main__":
    unittest.main()
