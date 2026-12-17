"""Opt-in live check using only synthetic input and a temporary journal."""
import tempfile
from pathlib import Path

from skincare_agent.agent import SkincareAgent
from skincare_agent.journal import HashJournal
from skincare_agent.xai_agent import XAIResearcher


def main():
    client = XAIResearcher.configured()
    if not client.enabled:
        raise SystemExit("Groq не настроен.")
    with tempfile.TemporaryDirectory() as folder:
        journal = HashJournal(Path(folder) / "events.jsonl")
        agent = SkincareAgent(journal, researcher=client)
        _, reply = agent.handle("Зачем в косметике бета-глюкан?")
        if reply.action != "ai_answer":
            raise SystemExit("Не получен ответ Groq. Проверь подключение и лимиты.")
        print("Groq QA OK")
        state, _ = agent.handle("/analyze")
        _, reply = agent.handle("Beauty of Joseon Green Plum Refreshing Cleanser, крем, SPF", state)
        if reply.action != "researched":
            raise SystemExit("Онлайн-разбор недоступен. Сработал локальный сценарий.")
        if not all(word in reply.text.casefold() for word in ("утро", "вечер")):
            raise SystemExit("Ответ получен, проверь структуру разбора.")
        print("Analysis OK")
        if not reply.text.startswith("Веб-поиск выполнен."):
            raise SystemExit("Модель ответила без подтверждённого поиска.")
        print("Browser Search OK")


if __name__ == "__main__":
    main()
