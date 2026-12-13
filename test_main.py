import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock
from main import build_plan
from knowledge_loader import load_profile, PROFILE_FILES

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

    def test_profile_payload(self):
        client = Mock()
        client.responses.create.return_value.output_text = "Plan"
        build_plan("Find grants", client, "test-model", "Example profile")
        args = client.responses.create.call_args.kwargs
        self.assertEqual(json.loads(args["input"]), {
            "funding_request": "Find grants",
            "organization_profile": "Example profile"
        })
        self.assertNotIn("Example profile", args["instructions"])

class ProfileTests(unittest.TestCase):
    def test_load_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in PROFILE_FILES:
                (Path(directory) / name).write_text("Example " + name, encoding="utf-8")
            result = load_profile(directory)
            for name in PROFILE_FILES:
                self.assertIn("Example " + name, result)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                load_profile(directory)

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / PROFILE_FILES[0]).write_text(" ", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(directory)

if __name__ == "__main__":
    unittest.main()
