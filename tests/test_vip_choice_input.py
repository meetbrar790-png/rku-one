"""Regression checks for the public numeric choice input (not a browser test)."""
import pathlib
import re
import unittest

HTML = (pathlib.Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")


class VipChoiceInputTests(unittest.TestCase):
    def test_input_attributes(self):
        tag = re.search(r'<input id="vipChoiceInput"[^>]*>', HTML).group()
        self.assertIn('maxlength="12"', tag)
        self.assertIn('inputmode="numeric"', tag)
        self.assertIn('type="text"', tag)

    def test_client_validation_and_boundaries(self):
        self.assertIn('if(raw.length>12)', HTML)
        self.assertIn('if(n===1||n===11)', HTML)
        self.assertIn('if(n>=1001)', HTML)
        self.assertIn('no number has been reserved', HTML)
        self.assertIn('if(n<2||n>1000)', HTML)
