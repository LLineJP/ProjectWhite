import PySide6.QtWidgets
from PySide6.QtCore import Qt, Signal, Slot


class OutputWindow(PySide6.QtWidgets.QWidget):
    def __init__(self):

        # 初期化
        super().__init__()

        self.is_first_output = False

        # サイズ宣言（何かしらアウトプットの表示が対応されるまで一回解除中）
        self.window_width = 300
        self.window_height = 60

        # 最前面固定
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)

        # ウィンドウ名変更
        self.setWindowTitle("Project White output")

        # レイアウト宣言
        layout = PySide6.QtWidgets.QHBoxLayout()

        # サイズ固定（何かしらアウトプットの表示が対応されるまで一回解除中）
        # self.setFixedSize(self.window_width, self.window_height)

        # ラベル宣言
        self.label = PySide6.QtWidgets.QLabel(self)

        # ラベルを配置
        layout.addWidget(self.label)

        # ラベルに文字を指定
        self.label.setText("")

        # レイアウトを反映
        self.setLayout(layout)

    pls_show_me = Signal()

    # 返信を受け取ってラベルに表示したい。
    @Slot(str)
    def receive_message(self, response):
        self.is_first_output = True
        self.label.setText(response)
        self.pls_show_me.emit()

    @Slot()
    def new_message_started(self):
        self.is_first_output = True

    @Slot(str)
    # LLMが空文字を送ってきたとき、それを除外し最初のチャンクでラベルをクリア
    def receive_chunk(self, chunk):
        if self.is_first_output and chunk.strip():
            self.label.clear()
            self.is_first_output = False
            self.pls_show_me.emit()

        self.label.setText(self.label.text() + chunk)
