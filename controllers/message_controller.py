import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

from ollama import chat
from PySide6.QtCore import QObject, QThread, Signal, Slot

llm_model = "hf.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive:Q4_K_M"
# llm_model = "qwen3.5:4b"
ollama_path = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")

keep_alive = "1m"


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

    request_summary = Signal(list)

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

    @Slot(list)
    def receive_summary_request(self, history):
        self.request_summary.emit(history)

    @Slot(str)
    def receive_summary(self, summary):
        self.history_manager.apply_summary(summary)

    # TODO スレッドの安全な終了を実装する。
    def start_thread(self):
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.summary_thread = QThread()

        self.worker = Worker()  # スレッドでやる仕事を決める。
        self.summary_maker = SummaryMaker()

        self.worker.moveToThread(self.llm_thread)  # ワーカーを仕事場に移動
        self.summary_maker.moveToThread(self.summary_thread)

        # いっぱいコネクト
        self.request_llm.connect(self.worker.process_request)

        self.worker.llm_error.connect(self.receive_error)

        self.summary_maker.llm_error.connect(self.receive_error)

        self.worker.chunk_received.connect(self.receive_chunk)

        self.worker.response_received.connect(self.receive_message)

        self.history_manager.summarize_this.connect(self.receive_summary_request)

        self.request_summary.connect(self.summary_maker.summarize_request)

        self.summary_maker.summarize_done.connect(self.receive_summary)

        self.llm_thread.start()  # 仕事を開始させる。
        self.summary_thread.start()

    def command_helper(self, message):
        if message.startswith("/forget"):
            self.history_manager.history = []
            return True

        elif message.startswith("/history"):
            print(["It's history:"] + self.history_manager.history)
            return True

        elif message.startswith("/compact"):
            self.history_manager.summarize_this.emit(self.history_manager.history)
            print("Summarized!")
            return True

        elif message.startswith("/ollama"):
            subprocess.Popen(
                [ollama_path, "serve"], creationflags=subprocess.CREATE_NO_WINDOW
            )
            print("Launced Ollama!")
            return True

        return False

    def cleanup(self):
        self.llm_thread.quit()
        self.summary_thread.quit()
        self.llm_thread.wait()
        self.summary_thread.wait()


class HistoryManager(QObject):
    summarize_this = Signal(list)

    def __init__(self):
        super().__init__()
        self.history: list[dict] = []
        self.max_history = 20
        # TODO 後で直近の履歴N個を要約の対象外とし、文章を詳細に保持
        self.recent_history_count = 4
        self.persona_path = Path("persona.md")

        self.persona_path.touch()  # persona.mdが無いとき用に作っておく。別にあってもエラーにならない。
        self.persona = self.persona_path.read_text(encoding="utf-8")
        self.apply_persona(self.history)

    def update_history(self, message, role):
        self.history.append(format_message(message, role))
        if len(self.history) > self.max_history:
            self.summarize_this.emit(self.history)
        return self.history

    def apply_summary(self, summary):
        print(["before: "] + self.history)  # debug
        self.history = [format_message(summary, "user")]
        self.apply_persona(self.history)
        print(["after: "] + self.history)  # debug

    def apply_persona(self, history):
        history.insert(0, format_message(self.persona, "system"))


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
        is_connected, reason = connection_check(self.ollama_url)
        if is_connected:
            response: list = []
            try:
                for chunk in generate_response(history):
                    response.append(chunk)
                    self.chunk_received.emit(chunk)

                self.response_received.emit("".join(response))
            except Exception as e:  # noqa: BLE001 TODO:捕捉範囲が広すぎるという警告を一時的に抑えている。
                self.llm_error.emit(str(e))
        else:
            self.llm_error.emit(str(reason))


class SummaryMaker(QObject):
    summarize_done = Signal(str)
    llm_error = Signal(str)

    def __init__(self):
        super().__init__()
        self.ollama_url = "http://localhost:11434/"

    @Slot(list)
    def summarize_request(self, history):
        is_connected, reason = connection_check(self.ollama_url)
        if is_connected:
            summary = generate_summary(history)  # TODO 例外処理を実装
            self.summarize_done.emit(summary)
        else:
            self.llm_error.emit(str(reason))


def generate_response(history):  # historyを送信し返答を受け取る。
    response = chat(
        model=llm_model,
        messages=history,
        think=False,
        stream=True,
        keep_alive=keep_alive,
    )
    # 返答を順番（ストリーミング）に受け取る。
    for chunk in response:
        print(repr(chunk.message))
        yield chunk.message.content


def format_message(message, role):
    response = {"role": role, "content": message}
    return response


def generate_summary(history):
    transcript = "\n".join(
        f"{m['role']}: {m['content']}" for m in history if m["content"]
    )
    wording = (
        f"以下は会話履歴です。\n\n{transcript}\n\n"
        "上の会話の重要な情報を日本語で要約してください。要約本文だけを出力してください。"
    )
    pls_make_summary = [format_message(wording, "user")]
    # 以降(chat の呼び出し)はそのまま
    summary = chat(
        model=llm_model,
        messages=pls_make_summary,
        think=False,
        options={"num_predict": 500, "temperature": 0.2},
        keep_alive=0,
    )
    print(repr(summary))  # debug
    return summary.message.content


def connection_check(url):
    try:
        with urllib.request.urlopen(url, timeout=1):
            return (True, None)
    except urllib.error.URLError as e:
        return (False, e)
    except ConnectionError as e:
        return (False, e)
    except TimeoutError as e:
        return (False, e)
    except ValueError as e:
        return (False, e)
