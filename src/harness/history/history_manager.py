from pathlib import Path

from ...utils import utils


class HistoryManager:
    def __init__(self, max_history, persona_path, memory_path):
        self.history: list[dict] = []
        self.max_history = max_history

        # ペルソナ適用
        self.persona_path = Path(persona_path)
        self.persona = self._read_or_create(self.persona_path)
        self.apply_persona(self.history)

        # 記憶適用
        self.memory_path = Path(memory_path)
        self.memory = self._read_or_create(self.memory_path)
        self.apply_memory(self.history)

    def _read_or_create(self, path: Path) -> str:
        path.touch()  # 無いとき用に作っておく。別にあってもエラーにならない。
        return path.read_text(encoding="utf-8")

    def update_history(self, message, role):
        self.history.append(utils.format_message(message, role))
        return self.history

    def apply_summary(self, summary):
        self.history = [utils.format_message(summary, "user")]
        self.apply_persona(self.history)
        self.apply_memory(self.history)

    def apply_persona(self, history):
        history.insert(0, utils.format_message(self.persona, "system"))

    def apply_memory(self, history):
        history.insert(0, utils.format_message(self.memory, "system"))

    def add_memory(self, summary):
        with self.memory_path.open("a", encoding="utf-8") as f:
            f.write(summary + "\n\n")
        self.memory += summary + "\n\n"

    def needs_summary(self):
        return len(self.history) > self.max_history
