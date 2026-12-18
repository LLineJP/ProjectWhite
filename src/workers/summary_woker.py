from ollama import chat
from PySide6.QtCore import QObject, Signal, Slot

from ..harness import utils


class SummaryWorker(QObject):
    summarize_done = Signal(str)
    llm_error = Signal(str)

    def __init__(self, model: str):
        super().__init__()
        self.ollama_url = "http://localhost:11434/"
        self.llm_model = model

    @Slot(list)  # 履歴を受け取り要約を返す。
    def summarize_request(self, history):
        is_connected, reason = utils.connection_check(self.ollama_url)
        if is_connected:
            summary = generate_summary(self, history)  # TODO 例外処理を実装
            self.summarize_done.emit(summary)
        else:
            self.llm_error.emit(str(reason))


def generate_summary(self, history):
    # フォーマットを変換しないと要約してくれないので1メッセージに整形する。
    transcript = "\n".join(
        f"{m['role']}: {m['content']}" for m in history if m["content"]
    )

    wording = (
        f"以下は会話履歴です。\n\n{transcript}\n\n"
        "上の会話の重要な情報を日本語で要約してください。要約本文だけを出力してください。"
    )

    pls_make_summary = [utils.format_message(wording, "user")]

    summary = chat(
        model=self.llm_model,
        messages=pls_make_summary,
        think=False,
        options={"num_predict": 500, "temperature": 0.2, "num_ctx": 8192},
        keep_alive=0,
    )
    return summary.message.content
