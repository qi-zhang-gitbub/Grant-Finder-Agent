import unittest
from unittest.mock import Mock, patch
from workflow import run_workflow, Plan, Selection, CATEGORIES, Leads, Lead
from schemas import GrantBatch

class WorkflowTests(unittest.TestCase):
    @patch("workflow.extract_webpage")
    @patch("workflow.search_web")
    @patch("workflow.parse")
    def test_staged_budget(self, parse, search, extract):
        urls = [f"https://fund{i}.example/grant" for i in range(6)]
        parse.side_effect = [Plan(queries=list(CATEGORIES)),
            Leads(leads=[Lead(name="Grant", funder="Funder", source_url=urls[0])]),
            Selection(urls=["https://unknown.example/"] + urls),
            GrantBatch(grants=[])]
        search.side_effect = [[{"url": u, "title": "Grant", "content": "Example"}] for u in urls] + [[{"url": urls[0]}]]
        extract.return_value = []
        report = run_workflow("grants", Mock(), Mock(), "test", log=lambda _: None)
        self.assertEqual(search.call_count, 7)
        self.assertEqual(extract.call_count, 5)
        self.assertIn("official searches 1/1", report)
        self.assertEqual(parse.call_count, 4)
        self.assertIn("extractions 0/5 successful", report)
        self.assertEqual(extract.call_args_list[0].args[0], urls[0])

    @patch("workflow.search_web")
    @patch("workflow.parse")
    def test_invalid_plan(self, parse, search):
        parse.return_value = Plan(queries=["same"] * 6)
        with self.assertRaises(ValueError):
            run_workflow("grants", Mock(), Mock(), "test")
        search.assert_not_called()

    def test_directory_detection(self):
        from validators import is_directory
        self.assertTrue(is_directory("https://maryland.grantwatch.com/grants"))
        self.assertFalse(is_directory("https://grantwatch.com.example.org/grants"))
