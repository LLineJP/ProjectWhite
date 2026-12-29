import os
import subprocess

from PySide6.QtCore import QObject, QThread, Signal, Slot

from ..harness import main_loop
from ..harness.history import history_manager
from ..utils.config_controller import load_config
from .workers import llm_worker
from .workers import summary_worker as summary_woker

llm_model, keep_alive = load_config("llm", "model", "keep_alive")
max_history = load_config("history", "max_history")

persona_path = r"context\persona.md"
memory_path = r"context\memory.md"

ollama_path = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")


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

    request_summary = Signal(list, str)  # リストと用途

    def __init__(self):
        super().__init__()  # 初期化
        self.history_manager = history_manager.HistoryManager(
            max_history, persona_path, memory_path
        )
        self.llm_thread = QThread()  # スレッド（本体とは別の作業場所）を作る
        self.summary_thread = QThread()

        self.setup_workers()

    @Slot(str)  # 入力を受け取り、コマンドを確認、履歴に追加しWorkerへ。
    def send_to_worker(self, message):
        if self.command_helper(message):
            return
        print("[DEBUG] INPUT IS " + str(message))
        history = self.history_manager.update_history(message, "user")
        self.request_llm.emit(history)
        self.is_thinking.emit(True)
        self.new_message_started.emit()

    @Slot(str)  # 返信を履歴に追加し出力へ。
    def receive_message(self, response):
        result = main_loop.agent_loop(llm_model, self.history_manager.history)

        if isinstance(result, list):
            output = result[-1].content  # pyright: ignore[reportAttributeAccessIssue]
        else:
            output = str(result)

        if self.history_manager.needs_summary():
            self.request_summary.emit(self.history_manager.history, "compact")

        self.returned_message.emit(output)
        self.is_thinking.emit(False)

    @Slot(str)  # エラーをoutputnに転送
    def receive_error(self, error):
        self.returned_message.emit(error)
        self.is_thinking.emit(False)

    @Slot(str)  # ストリーミング出力の断片をoutputに。
    def receive_chunk(self, chunk):
        self.returned_chunk.emit(chunk)

    @Slot(str, str)  # 要約を受け取り反映
    def receive_summary(self, summary, purpose):
        if purpose == "compact":
            self.history_manager.apply_summary(summary)
        elif purpose == "remember":
            self.history_manager.add_memory(summary)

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
            self.request_summary.emit(self.history_manager.history, "compact")
            print("Summarized!")
            return True

        elif message.startswith("/ollama"):
            subprocess.Popen(
                [ollama_path, "serve"], creationflags=subprocess.CREATE_NO_WINDOW
            )
            print("Launced Ollama!")
            return True

        elif message.startswith("/remember"):
            self.request_summary.emit(self.history_manager.history, "remember")
            return True

        return False

    def cleanup(self):
        self.llm_thread.quit()
        self.summary_thread.quit()
        self.llm_thread.wait()
        self.summary_thread.wait()
