from ollama import chat
from PySide6.QtCore import QObject, Signal, Slot

from . import utils


class LLMWorker(QObject):
    # メッセージを返信するシグナル。
    # receive_messageとつながっている。
    response_received = Signal(str)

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
        is_connected, reason = utils.connection_check(self.ollama_url)
        if is_connected:
            response: list = []

            try:
                for chunk in self.generate_response(history):
                    response.append(chunk)
                    self.chunk_received.emit(chunk)

                    # 要約用に全部を１文にしたものを作る。
                self.response_received.emit("".join(response))

                # エラー発生時それを文字列として返す。
            except Exception as e:  # noqa: BLE001 TODO:捕捉範囲が広すぎるという警告を一時的に抑えている。
                self.llm_error.emit(str(e))

        else:  # 通信失敗時の理由表示
            self.llm_error.emit(str(reason))

    def generate_response(self, history):  # historyを送信し返答を受け取る。
        response = chat(
            model=self.llm_model,
            messages=history,
            think=False,
            stream=True,
            keep_alive=self.keep_alive,
            options={"num_ctx": 8192},
        )

        # 返答を順番（ストリーミング）に受け取る。
        for chunk in response:
            print(repr(chunk.message))
            yield chunk.message.content
