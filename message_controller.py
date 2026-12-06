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

    returned_chunk = Signal(str)

    is_thinking = Signal(bool)

    new_message_started = Signal()

    def __init__(self):
        super().__init__()  # 初期化
        self.history_manager = HistoryManager()
        self.start_thread()

    @Slot(str)  # InputをWorkerに渡すメソッド
    def send_to_worker(self, message):
        if self.command_helper(message):
            return
        history = self.history_manager.update_history(message, "user")
        self.request_llm.emit(history)
        self.is_thinking.emit(True)
        self.new_message_started.emit()

    @Slot(str)  # Workerから受け取った返信をOutputに渡すメソッド。
    def receive_message(self, response):
        self.history_manager.update_history(response, "assistant")
        self.returned_message.emit(response)
        self.is_thinking.emit(False)

    @Slot(str)
    def receive_error(self, error):
        self.returned_message.emit(error)
        self.is_thinking.emit(False)

    @Slot(str)
    def receive_chunk(self, chunk):
        self.returned_chunk.emit(chunk)

    def start_thread(self):
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.sammury_thread = QThread()

        self.worker = Worker()  # スレッドでやる仕事を決める。
        self.sammury_maker = SammuryMaker()

        self.worker.moveToThread(self.llm_thread)  # ワーカーを仕事場に移動
        self.sammury_maker.moveToThread(self.sammury_thread)

        # いっぱいコネクト
        self.request_llm.connect(self.worker.process_request)

        self.worker.llm_error.connect(self.receive_error)

        self.worker.chunk_received.connect(self.receive_chunk)

        self.worker.response_received.connect(self.receive_message)

        self.llm_thread.start()  # 仕事を開始させる。
        self.sammury_thread.start()

    def command_helper(self, message):
        if message == "/forget":
            self.history_manager.history = []
            return True

        return False


class HistoryManager:
    def __init__(self):
        self.history: list[dict] = []
        self.max_history = 20

    def update_history(self, message, role):
        self.history.append(format_message(message, role))
        if len(self.history) > self.max_history:
            self.history.pop(0)
        return self.history


class Worker(QObject):
    # メッセージを返信するシグナル。
    # receive_messageとつながっている。
    response_received = Signal(str)

    chunk_received = Signal(str)

    # LLMが応答なかった場合使うシグナル。
    llm_error = Signal(str)

    def __init__(self):
        super().__init__()
        self.ollama_url = "http://localhost:11434/"

    @Slot(list)
    def process_request(self, history):
        if self.connection_check(self.ollama_url):
            response: list = []
            for chunk in generate_response(history):
                response.append(chunk)
                self.chunk_received.emit(chunk)

            self.response_received.emit("".join(response))
        else:
            self.llm_error.emit("URLError")

    def connection_check(self, url):
        try:
            # timeoutを指定して接続（秒）
            with urllib.request.urlopen(url, timeout=1):
                return True
        except urllib.error.URLError:
            return False

class SammuryMaker(QObject):
    pass

def generate_response(history):  # historyを送信し返答を受け取る。
    response = chat(model=llm_model, messages=history, stream=True)
    # 返答を順番（ストリーミング）に受け取る。
    for chunk in response:
        yield chunk.message.content


def format_message(message, role):
    response = {"role": role, "content": message}
    return response


def generate_sammury(history):
    wording = "以下の文章を要約してください。"
    pls_make_sammury = [format_message(wording, "system")]
    pls_make_sammury.extend(history)

    sammury = chat(
        model=llm_model,
        messages=pls_make_sammury,
        options={"num_predict": 500, "temperature": 0.2},
    )
    return sammury.message.content
