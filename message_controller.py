import urllib.error
import urllib.request

from ollama import chat
from PySide6.QtCore import QObject, QThread, Signal, Slot

llm_model = "hf.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive:Q4_K_M"


class MessageController(QObject):
    # ワーカーに仕事を依頼するシグナル
    # process_requestとつながっている。
    request_llm = Signal(list)

    # ワーカーから出力を受け取るシグナル
    # response_receivedとつながっている。
    returned_message = Signal(str)

    def __init__(self):
        super().__init__()  # 初期化
        self.history_manager = HistoryManager()
        self.start_thread()

    @Slot(str)  # InputをWorkerに渡すメソッド
    def send_to_worker(self, message):
        history = self.history_manager.update_history(message, "user")
        self.request_llm.emit(history)

    @Slot(str)  # Workerから受け取った返信をOutputに渡すメソッド。
    def receive_message(self, response):
        self.history_manager.update_history(response, "assistant")
        self.returned_message.emit(response)

    @Slot(str)
    def receive_error(self, error):
        self.returned_message.emit(error)

    def start_thread(self):
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.worker = Worker()  # スレッドでやる仕事を決める。

        self.worker.moveToThread(self.llm_thread)  # ワーカーを仕事場に移動

        # いっぱいコネクト
        self.request_llm.connect(self.worker.process_request)

        self.worker.response_received.connect(self.receive_message)

        self.worker.llm_error.connect(self.receive_error)

        self.llm_thread.start()  # 仕事を開始させる。


class HistoryManager:
    def __init__(self):
        self.history: list[dict] = []
        self.max_history = 20

    def create_message(self, message, role):
        response = {"role": role, "content": message}
        return response

    def update_history(self, message, role):
        self.history.append(self.create_message(message, role))

        if len(self.history) > self.max_history:
            self.history.pop(0)
        return self.history


class Worker(QObject):
    # メッセージを返信するシグナル。
    # receive_messageとつながっている。
    response_received = Signal(str)

    # LLMが応答なかった場合使うシグナル。
    llm_error = Signal(str)

    def __init__(self):
        super().__init__()
        self.ollama_url = "http://localhost:11434/"

    @Slot(list)
    def process_request(self, history):
        if self.connection_check(self.ollama_url):
            self.response = generate_response(history)
            self.response_received.emit(self.response)
        else:
            self.llm_error.emit("URLError")

    def connection_check(self, url):
        try:
            # timeoutを指定して接続（秒）
            with urllib.request.urlopen(url, timeout=1):
                return True
        except urllib.error.URLError:
            return False


def generate_response(history):  # メッセージを送信し、返信を受け取る。
    response = chat(model=llm_model, messages=history)
    return response.message.content
