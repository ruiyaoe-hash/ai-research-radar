import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ingest_x import convert

class XTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((Path(__file__).parent / "fixtures/x_sample.jsonl").read_text(encoding="utf-8"))
        self.sources = {"simonw":{"id":"simon-willison","name":"Simon Willison","kind":"person","research_domains":[]}}
    def test_import(self):
        self.record.update(thread_id="thread-1", thread_position=2)
        a = convert(self.record, self.sources)
        self.assertEqual(a["dedupe_key"], "x:1234567890")
        self.assertEqual(a["thread_position"], 2)
        self.assertEqual(a["published_at"], self.record["published_at"])
    def test_mismatch(self):
        self.record["post_id"] = "42"
        with self.assertRaises(ValueError):
            convert(self.record, self.sources)
    def test_unknown_author(self):
        self.record["author_handle"] = "unknown"
        with self.assertRaises(ValueError):
            convert(self.record, self.sources)
    def test_derived(self):
        self.record.update(post_id=None, url="https://x.com/simonw")
        self.assertEqual(convert(self.record, self.sources)["id_quality"], "derived")

