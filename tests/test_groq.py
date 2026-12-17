import io
import json
import unittest
from unittest.mock import patch

from skincare_agent.xai_agent import XAIError, XAIResearcher


class GroqTests(unittest.TestCase):
    def setUp(self):
        self.client = XAIResearcher("dummy", "https://example.invalid", "test")

    @patch("skincare_agent.xai_agent.urlopen")
    def test_protocol(self, request):
        for mode in ("routine", "replacement", "qa"):
            request.return_value = io.BytesIO(json.dumps({"choices": [{
                "message": {"content": "ответ", "executed_tools": [{}]}, "finish_reason": "stop"
            }]}).encode())
            answer = self.client.analyze_text("тест", mode=mode)
            data = json.loads(request.call_args.args[0].data)
            self.assertIn("messages", data)
            self.assertNotIn("input", data)
            if mode != "qa":
                self.assertEqual(data["tools"], [{"type": "browser_search"}])
                self.assertIn("поиск выполнен", answer)
            else:
                self.assertNotIn("tools", data)

    @patch("skincare_agent.xai_agent.urlopen")
    def test_invalid_responses(self, request):
        for body in (b"bad", b"null", b'{"choices":[]}', b'{"choices":[{"message":null}]}'):
            request.return_value = io.BytesIO(body)
            with self.assertRaises(XAIError):
                self.client.analyze_text("тест")
        request.side_effect = TimeoutError()
        with self.assertRaises(XAIError):
            self.client.analyze_text("тест")
