import unittest
from datetime import date
from schemas import Grant
from validators import validate
from report import render_report
from schemas import GrantBatch

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 13)
        self.url = "https://example.org/grant"
        self.quote = "Applications accepted until January 31, 2027."
        self.pages = {self.url: self.quote}
        self.grant = Grant(name="Example", funder="Example", url=self.url,
            official_source=True, deadline=date(2027,1,31), rolling=False,
            status="open", award_min=1000, award_max=5000,
            evidence=self.quote, eligibility="unknown", fit="Example")
    def check(self, **changes):
        return validate(self.grant.model_copy(update=changes), self.pages,
                        self.today, 1000, 25000)[0]
    def test_expired(self):
        self.assertEqual(self.check(deadline=date(2026,7,26)), "Excluded")
    def test_amount(self):
        self.assertEqual(self.check(award_min=150000, award_max=150000), "Excluded")
    def test_missing_source(self):
        self.assertEqual(self.check(official_source=False), "Unverified")
    def test_missing_quote(self):
        self.assertEqual(self.check(evidence="Invented evidence not on page"), "Unverified")
    def test_unknown_deadline(self):
        self.assertEqual(self.check(deadline=None), "Unverified")
    def test_candidate(self):
        self.assertEqual(self.check(), "Evidence-supported candidate")
    def test_duplicate(self):
        report = render_report(GrantBatch(grants=[self.grant,self.grant]), self.pages,
                               self.today,1000,25000)
        self.assertIn("Evidence-supported candidate (1)", report)
