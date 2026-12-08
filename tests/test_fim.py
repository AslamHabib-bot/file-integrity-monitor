import tempfile
import unittest
from pathlib import Path

from fim import baseline
from fim.compare import compare
from fim.hasher import scan


class FimTests(unittest.TestCase):
    def test_detects_changes(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.txt").write_text("one")
            Path(d, "b.txt").write_text("two")
            old, _ = scan(d)
            Path(d, "a.txt").write_text("changed")
            Path(d, "b.txt").unlink()
            Path(d, "c.txt").write_text("new")
            result = compare(old, scan(d)[0])
            self.assertEqual(result["modified"], ["a.txt"])
            self.assertEqual(result["deleted"], ["b.txt"])
            self.assertEqual(result["added"], ["c.txt"])

    def test_tampered_baseline_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "base.json")
            baseline.save(path, {"files": {"a": "123"}}, "key")
            path.write_text(path.read_text().replace("123", "999"))
            with self.assertRaises(ValueError):
                baseline.load(path, "key")
