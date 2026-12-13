import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock
from agent import run_agent, MAX_SEARCHES
from tools.search import search_web

def call(i):
    return NS(type="function_call", name="search_web",
              arguments='{"query":"Maryland grants"}', call_id=str(i))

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
            NS(output=[call(1)]), NS(output=[], output_text="Report")]
        self.assertEqual(run_agent("grants", model, search, "test", log=lambda x: None), "Report")
        search.search.assert_called_once()
        history = model.responses.create.call_args.kwargs["input"]
        self.assertEqual(history[-1]["type"], "function_call_output")

    def test_budget(self):
        model, search = Mock(), Mock()
        search.search.return_value = {"results":[]}
        model.responses.create.side_effect = [
            NS(output=[call(i)]) for i in range(MAX_SEARCHES)
        ] + [NS(output=[], output_text="Final")]
        self.assertEqual(run_agent("grants", model, search, "test", log=lambda x: None), "Final")
        self.assertEqual(search.search.call_count, MAX_SEARCHES)
        self.assertEqual(model.responses.create.call_args.kwargs["tools"], [])

if __name__ == "__main__":
    unittest.main()
