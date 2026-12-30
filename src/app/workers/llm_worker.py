from PySide6.QtCore import QObject, Signal, Slot

from ...harness.main_loop import agent_loop


class LLMWorker(QObject):
    # メッセージを返信するシグナル。
    # receive_messageとつながっている。
    response_received = Signal(list)

    chunk_received = Signal(str)

    # LLMが応答なかった場合使うシグナル。
    llm_error = Signal(str)

    def __init__(self, model, keep_alive):
        super().__init__()
        self.ollama_url = "http://localhost:11434/"
        self.llm_model = model
        self.keep_alive = keep_alive

    @Slot(list)
    def process_request(self, history):
        try:
            new_messages = agent_loop(
                self.llm_model,
                history,
                self.keep_alive,
                on_chunk=self.chunk_received.emit,
            )
            self.response_received.emit(new_messages)
        except Exception as e:  # noqa: BLE001 - 捕捉範囲が広すぎるというエラーの抑制
            self.llm_error.emit(str(e))
