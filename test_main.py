import unittest
from unittest.mock import Mock
from main import build_plan

class PlanTests(unittest.TestCase):
    def test_model_call(self):
        client = Mock()
        client.responses.create.return_value.output_text = "Research plan"
        self.assertEqual(build_plan("Maryland grants", client, "test-model"), "Research plan")
        args = client.responses.create.call_args.kwargs
        self.assertEqual(args["input"], "Maryland grants")
        self.assertIn("Never invent", args["instructions"])

    def test_empty_request(self):
        client = Mock()
        with self.assertRaises(ValueError):
            build_plan(" ", client, "test-model")
        client.responses.create.assert_not_called()

if __name__ == "__main__":
    unittest.main()
