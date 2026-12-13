import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock
from agent import run_agent, MAX_SEARCHES
from tools.search import search_web
from tools.extract import extract_webpage
from datetime import date
import json

def call(i):
    return NS(type="function_call", name="search_web",
              arguments=json.dumps({"query": f"Maryland grants {i}"}), call_id=str(i))

class AgentTests(unittest.TestCase):
    def test_search_adapter(self):
        client = Mock()
        client.search.return_value = {"results": [{"title":"Grant","url":"https://example.org","content":"Example"}]}
        self.assertEqual(search_web("grants", client)[0]["title"], "Grant")
        self.assertEqual(client.search.call_args.kwargs["search_depth"], "basic")

    def test_tool_roundtrip(self):
        model, search = Mock(), Mock()
        search.search.return_value = {"results":[]}
        model.responses.create.side_effect = [
            NS(output=[call(1)]), NS(output=[call(2)]), NS(output=[call(3)]), NS(output=[], output_text="Report")]
        self.assertIn("Report", run_agent("grants", model, search, "test", log=lambda x: None))
        self.assertEqual(search.search.call_count, 3)
        history = model.responses.create.call_args.kwargs["input"]
        self.assertEqual(history[-1]["type"], "function_call_output")

    def test_budget(self):
        model, search = Mock(), Mock()
        search.search.return_value = {"results":[]}
        model.responses.create.side_effect = [
            NS(output=[call(i)]) for i in range(MAX_SEARCHES)
        ] + [NS(output=[], output_text="Final")]
        self.assertIn("Final", run_agent("grants", model, search, "test", log=lambda x: None))
        self.assertEqual(search.search.call_count, MAX_SEARCHES)
        self.assertEqual(model.responses.create.call_args.kwargs["tools"], [])

    def test_extraction_roundtrip(self):
        model, search = Mock(), Mock()
        url = "https://example.org/grants"
        search.search.return_value = {"results": [{"url": url}]}
        search.extract.return_value = {"results": [{"url": url, "raw_content": "Applications accepted"}]}
        extract_call = NS(type="function_call", name="extract_webpage",
                          arguments=json.dumps({"url": url}), call_id="extract")
        model.responses.create.side_effect = [
            NS(output=[call(i)]) for i in range(3)
        ] + [NS(output=[extract_call]), NS(output=[], output_text="Report")]
        self.assertEqual(run_agent("grants", model, search, "test", log=lambda x: None), "Report")
        search.extract.assert_called_once()
        first = model.responses.create.call_args_list[0].kwargs
        self.assertEqual(first["tool_choice"], "required")
        self.assertEqual(json.loads(first["input"][0]["content"])["current_date"], date.today().isoformat())

    def test_unknown_url_rejected(self):
        client = Mock()
        with self.assertRaises(ValueError):
            extract_webpage("https://example.org", client, set())
        client.extract.assert_not_called()

if __name__ == "__main__":
    unittest.main()
