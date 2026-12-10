import os
import subprocess
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal, Slot

from ..workers import llm_worker, summary_woker, utils

llm_model = "hf.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive:Q4_K_M"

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
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.summary_thread = QThread()

        self.setup_workers()

    @Slot(str)  # 入力を受け取り、コマンドを確認、履歴に追加しWorkerへ。
    def send_to_worker(self, message):
        if self.command_helper(message):
            return
        history = self.history_manager.update_history(message, "user")
        self.request_llm.emit(history)
        self.is_thinking.emit(True)
        self.new_message_started.emit()

    @Slot(str)  # 返信を履歴に追加し出力へ。
    def receive_message(self, response):
        self.history_manager.update_history(response, "assistant")
        self.returned_message.emit(response)
        self.is_thinking.emit(False)

    @Slot(str)  # エラーをoutputnに転送
    def receive_error(self, error):
        self.returned_message.emit(error)
        self.is_thinking.emit(False)

    @Slot(str)  # ストリーミング出力の断片をoutputに。
    def receive_chunk(self, chunk):
        self.returned_chunk.emit(chunk)

    @Slot(list)  # 要約をリクエスト
    def receive_summary_request(self, history):
        self.request_summary.emit(history)

    @Slot(str)  # 要約を受け取り反映
    def receive_summary(self, summary):
        self.history_manager.add_memory(summary)
        self.history_manager.memory = self.history_manager.memory_path.read_text(
            encoding="utf-8"
        )
        self.history_manager.apply_summary(summary)
        self.history_manager.apply_memory(self.history_manager.history)

    def setup_workers(self):
        self.gen_workers()
        self.connects()
        self.move_threads()
        self.start_threads()

    def gen_workers(self):
        self.llm_worker = llm_worker.LLMWorker(llm_model, keep_alive)
        self.summary_worker = summary_woker.SummaryWorker(llm_model)

    def move_threads(self):
        self.summary_worker.moveToThread(self.summary_thread)
        self.llm_worker.moveToThread(self.llm_thread)

    def start_threads(self):
        self.llm_thread.start()
        self.summary_thread.start()

    def connects(self):
        # いっぱいコネクト
        self.request_llm.connect(self.llm_worker.process_request)

        # エラー
        self.llm_worker.llm_error.connect(self.receive_error)
        self.summary_worker.llm_error.connect(self.receive_error)

        # LLM
        self.llm_worker.chunk_received.connect(self.receive_chunk)
        self.llm_worker.response_received.connect(self.receive_message)

        # 要約
        self.history_manager.summarize_this.connect(self.receive_summary_request)
        self.request_summary.connect(self.summary_worker.summarize_request)
        self.summary_worker.summarize_done.connect(self.receive_summary)

    def command_helper(self, message):
        if message.startswith("/forget"):
            self.history_manager.history = []
            self.history_manager.apply_persona(self.history_manager.history)
            self.history_manager.apply_memory(self.history_manager.history)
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

        elif message.startswith("/remember"):
            self.request_summary.emit(self.history_manager.history)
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

        self.memory_path = Path("memory.md")
        self.memory_path.touch()
        self.memory = self.memory_path.read_text(encoding="utf-8")
        self.apply_memory(self.history)

    def update_history(self, message, role):
        self.history.append(utils.format_message(message, role))
        if len(self.history) > self.max_history:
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
