import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from radar import add_unique

class DedupeTests(unittest.TestCase):
    def test_same_url_or_key(self):
        items = []
        self.assertTrue(add_unique(items, {"dedupe_key":"a", "url":"https://example.org/a"}))
        self.assertFalse(add_unique(items, {"dedupe_key":"b", "url":"https://example.org/a?utm_medium=x"}))
        self.assertFalse(add_unique(items, {"dedupe_key":"a", "url":"https://example.org/b"}))
        self.assertEqual(len(items), 1)

