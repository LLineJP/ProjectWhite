from ollama import chat
from PySide6.QtCore import QObject, QThread, Signal, Slot


class MessageController(QObject):
    # ワーカーに仕事を依頼するシグナル
    # process_requestとつながっている。
    request_llm = Signal(str)

    # ワーカーから出力を受け取るシグナル
    # response_receivedとつながっている。
    returned_message = Signal(str)

    def __init__(self):
        super().__init__()  # 初期化
        self.start_thread()

    @Slot(str)  # InputをWorkerに渡すメソッド
    def send_to_worker(self, message):
        self.request_llm.emit(message)

    @Slot(str)  # Workerから受け取った返信をOutputに渡すメソッド。
    def receive_message(self, response):
        self.returned_message.emit(response)

    def start_thread(self):
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.worker = Worker()  # スレッドでやる仕事を決める。

        self.worker.moveToThread(self.llm_thread)  # ワーカーを仕事場に移動

        # いっぱいコネクト
        self.request_llm.connect(self.worker.process_request)

        self.worker.response_received.connect(self.receive_message)

        self.llm_thread.start()  # 仕事を開始させる。


class Worker(QObject):
    # メッセージを返信するシグナル。
    # receive_messageとつながっている。
    response_received = Signal(str)

    def __init__(self):
        super().__init__()

    @Slot(str)
    def process_request(self, message):
        self.response = send_llm(message)
        self.response_received.emit(self.response)


def send_llm(message):  # メッセージを送信し、返信を受け取る。

    response = chat(
        model="hf.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive:Q4_K_M",
        messages=[
            {
                "role": "user",
                "content": message,
            },
        ],
    )
    return response.message.content
