"""tools/bench_rounds.py: majority per round and the tasks whose majority changed."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bench_rounds as br  # noqa: E402


class RoundsTests(unittest.TestCase):
    def test_strict_majority_counts_ties_as_votes(self):
        a, b = br.PAIR
        self.assertEqual(br.outcome([a, a, "tie"]), "win")
        self.assertEqual(br.outcome([a, "tie", b]), "none")
        self.assertEqual(br.outcome([b, b]), "loss")
        self.assertEqual(br.outcome([a, "tie"]), "none")

    def test_report_on_the_committed_rounds(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(br.main(["--rounds", "v4,v5", "--judges", "opus"]), 0)
        text = buf.getvalue()
        self.assertIn("| opus |", text)
        self.assertIn("v4 (16 โจทย์)", text)


if __name__ == "__main__":
    unittest.main()
