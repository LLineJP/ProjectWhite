from pathlib import Path

from PySide6.QtCore import QObject, Signal

from ..controllers.config_controller import load_config
from . import utils


class HistoryManager(QObject):
    summarize_this = Signal(list)

    def __init__(self):
        super().__init__()
        self.history: list[dict] = []
        self.max_history = load_config("history", "max_history")

        self.persona_path = Path("persona.md")
        self.persona_path.touch()  # persona.mdが無いとき用に作っておく。別にあってもエラーにならない。
        self.persona = self.persona_path.read_text(encoding="utf-8")
        self.apply_persona(self.history)

        self.memory_path = Path("memory.md")
        self.memory_path.touch()
        self.memory = self.memory_path.read_text(encoding="utf-8")
        self.apply_memory(self.history)

    def update_history(self, message, role):
        self.history.append(utils.format_message(message, role))
        if len(self.history) > self.max_history:  # type: ignore
            self.summarize_this.emit(self.history)
        return self.history

    def apply_summary(self, summary):
        self.history = [utils.format_message(summary, "user")]
        self.apply_persona(self.history)

    def apply_persona(self, history):
        history.insert(0, utils.format_message(self.persona, "system"))

    def apply_memory(self, history):
        history.insert(0, utils.format_message(self.memory, "system"))

    def add_memory(self, summary):
        with self.memory_path.open("a", encoding="utf-8") as f:
            f.write(summary + "\n\n")
