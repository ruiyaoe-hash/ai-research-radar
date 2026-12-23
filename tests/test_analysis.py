import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_deepseek import SHAPE, validate

class AnalysisTests(unittest.TestCase):
    def test_shape(self):
        self.assertTrue(validate(SHAPE))
    def test_invalid(self):
        self.assertFalse(validate({"importance":0}))
        self.assertFalse(validate(dict(SHAPE, confidence="certain")))
        self.assertFalse(validate(dict(SHAPE, importance=7)))

