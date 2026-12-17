import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skincare_agent import telegram_bot as bot


class TelegramTests(unittest.TestCase):
    def test_analysis_photo_and_text(self):
        messages = [{"text": "/analyze"}, {"photo": [{"file_id": "dummy"}]},
                    {"text": "пенка, крем"}, {"text": "🏠 В меню"}]
        updates = [{"update_id": i, "message": {"chat": {"id": 123}, **message}}
                   for i, message in enumerate(messages)]
        with tempfile.TemporaryDirectory() as folder, patch.multiple(
                bot.config, DATA_DIR=Path(folder), TELEGRAM_BOT_TOKEN="dummy",
                XAI_API_KEY="", OLLAMA_ENABLED=False), patch.object(
                    bot, "TelegramAPI") as transport, patch("builtins.print"):
            api = transport.return_value
            api.call.side_effect = [True, updates, StopIteration()]
            with self.assertRaises(StopIteration):
                bot.run_bot()
            sent = api.send_user_message.call_args_list
            self.assertEqual(len(sent), 4)
            self.assertIn("Фото", sent[1].args[1])
            self.assertIn("Вечер", sent[2].args[1])
            self.assertEqual(sent[3].args[2], bot.MAIN_KEYBOARD)
            self.assertNotIn("пенка", (Path(folder) / "events.jsonl").read_text(encoding="utf8"))
