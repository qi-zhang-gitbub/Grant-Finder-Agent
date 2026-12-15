import unittest
from datetime import date
from sponsor_workflow import score, passages, pick_passages, deadline_status, qualify, resolve_contact

class SponsorTests(unittest.TestCase):
    def test_score_bounds(self):
        self.assertEqual(score([5]*6),100)
        self.assertEqual(score([0]*6),0)
        self.assertEqual(score([5,0,0,0,0,0]),25)
    def test_invalid_score(self):
        with self.assertRaises(ValueError):
            score([6]*6)
    def test_evidence(self):
        chunks = passages("First sentence. Second sentence.\nThird sentence.")
        self.assertEqual(pick_passages(chunks,[1,1,-1,99]),["Second sentence."])
    def test_expired(self):
        self.assertEqual(deadline_status("2025-08-01","Deadline August 1, 2025",date(2026,12,14)),"expired deadline")
    def test_unsubstantiated_date(self):
        self.assertEqual(deadline_status("2027-01-01","No date",date(2026,12,14)),"unknown")
    def test_future_not_open(self):
        self.assertEqual(deadline_status("2027-01-01","Deadline 2027-01-01",date(2026,12,14)),"future deadline reported; open status unconfirmed")

    def test_rolling(self):
        self.assertEqual(deadline_status(None,"Applications open year-round.",date(2026,12,14)),"rolling reported; current availability unconfirmed")
    def test_qualification(self):
        self.assertEqual(qualify("direct opportunity","ineligible",["text"],"unknown"),"not qualified")
        self.assertEqual(qualify("direct opportunity","unknown",["text"],"unknown"),"outreach prospect")
    def test_relative_contact(self):
        self.assertEqual(resolve_contact("#apply","[Apply](#apply)","https://example.org/sponsors")[0],"https://example.org/sponsors#apply")
    def test_homepage(self):
        self.assertEqual(resolve_contact("https://example.org/","https://example.org/","https://example.org/")[0],"")


class MultiSourceTests(unittest.TestCase):
    def test_pool_retains_sources(self):
        from sponsor_workflow import evidence_pool
        official = "https://example.org/robotics"
        third = "https://tavily.com/knowledge/company"
        pool = evidence_pool({third:["Company profile"],official:["Robotics support"]},"example.org")
        self.assertEqual(pool,[(official,"Robotics support"),(third,"Company profile")])

    def test_fact_provenance(self):
        from sponsor_workflow import Fact, fact_records
        pool = [("https://example.org/grants","Annual grants")]
        facts = [Fact(field="recurrence",value="annual",evidence_index=0),
                 Fact(field="contact",value="unknown",evidence_index=9)]
        rows = fact_records(facts,pool,"example.org")
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["evidence"],"Annual grants")
        self.assertEqual(rows[0]["source"],pool[0][0])

    def test_historical_cycle(self):
        from sponsor_workflow import cycle_status
        self.assertIn("recurrence reported",cycle_status("expired deadline",True,[{"field":"recurrence"}]))
        self.assertNotIn("recurrence reported",cycle_status("expired deadline",True,[]))

    def test_authority(self):
        from sponsor_workflow import authority
        self.assertGreater(authority("https://example.org/sponsorship","example.org"),authority("https://tavily.com/knowledge/company","example.org"))
