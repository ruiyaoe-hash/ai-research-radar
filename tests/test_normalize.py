import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from radar import normalize_url, stable_id, timestamp, plain

class NormalizeTests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(normalize_url("https://twitter.com/a/status/123?utm_source=x#part"),
                         "https://x.com/a/status/123")
        self.assertEqual(normalize_url("not a url"), "")
    def test_time(self):
        self.assertEqual(timestamp("2026-01-01T09:00:00+01:00"), "2026-01-01T08:00:00Z")
        self.assertIsNone(timestamp("2026-01-01T09:00:00"))
    def test_text_and_id(self):
        self.assertEqual(plain("<p>Hello</p><script>hidden</script>"), "Hello")
        self.assertEqual(stable_id("a"), stable_id("a"))

