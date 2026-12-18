"""Tests for round_stats.py. Run: python3 -m unittest test_round_stats"""

import pathlib
import tempfile
import unittest

import round_stats

LOG = """\
## Context
- [accept] not a round: ignored

## Round 1
- [accept] a.py:1 — one (claude)
- [reject] a.py:2 — two (codex)

## Round 2
- [accept] a.py:1 — one (claude)
- [accept] a.py:2 — two (codex)
- [accept] a.py:3 — three (codex)
- [accept] a.py:4 — four (both)
- [accept] a.py:5 — five (claude)
- [defer] a.py:6 — six (claude)

## Result
"""


class RoundStats(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = pathlib.Path(self.tmp.name)
        self.log = self.dir / "decisions.md"
        self.log.write_text(LOG)

    def test_last_round_that_accepts_everything_warns(self):
        line, warnings = round_stats.report(self.log)
        self.assertIn("round 2", line)
        self.assertIn("5 accept", line)
        self.assertIn("0 reject", line)
        self.assertEqual(len(warnings), 1)

    def test_a_round_with_a_reject_is_quiet(self):
        line, warnings = round_stats.report(self.log, round_number=1)
        self.assertIn("1 accept", line)
        self.assertEqual(warnings, [])

    def test_a_spec_that_grew_past_a_tenth_warns(self):
        before, after = self.dir / "before.md", self.dir / "after.md"
        before.write_text("word " * 100)
        after.write_text("word " * 111)
        line, warnings = round_stats.report(self.log, round_number=1, before=before, after=after)
        self.assertIn("100 to 111 words", line)
        self.assertEqual(len(warnings), 1)
        after.write_text("word " * 110)
        self.assertEqual(round_stats.report(self.log, round_number=1, before=before, after=after)[1], [])


if __name__ == "__main__":
    unittest.main()
