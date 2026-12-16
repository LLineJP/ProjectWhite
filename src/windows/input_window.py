import PySide6.QtWidgets
from PySide6.QtCore import Qt, Signal, Slot

from ..controllers.config_controller import load_config


class InputWindow(PySide6.QtWidgets.QWidget):
    def __init__(self):
        super().__init__()  # 初期化

        # サイズ宣言
        self.window_width, self.window_height = load_config(
            "input_window", "window_width", "window_height"
        )

        # ウィンドウ系
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint  # 最前面固定
        )
        self.setWindowTitle("Project White input")  # ウィンドウ名変更

        # 色々宣言
        layout = PySide6.QtWidgets.QHBoxLayout()  # レイアウト宣言
        self.textbox = PySide6.QtWidgets.QLineEdit()  # テキストボックス
        self.textbox.setPlaceholderText("Enter Text...")  # 入力待ち文字

        self.button = PySide6.QtWidgets.QPushButton("Send")  # コマンドボタン

        self.setFixedSize(self.window_width, self.window_height)  # サイズ固定

        # ウィジェットに追加
        layout.addWidget(self.textbox)
        self.textbox.setClearButtonEnabled(True)  # テキストボックスの右に×を表示
        layout.addWidget(self.button)

        # 送信時処理
        self.button.clicked.connect(self.handle_user_input)

        self.textbox.returnPressed.connect(self.handle_user_input)

        self.setLayout(layout)  # レイアウトを反映

    def handle_user_input(self):
        # 送信時の処理
        self.input_text = self.textbox.text()  # 入力保持
        self.sended.emit(self.input_text)  # エミット（スロットを発火）
        self.textbox.clear()  # 入力クリア

    @Slot(bool)
    def thinking(self, is_thinking):
        if is_thinking:
            self.textbox.setPlaceholderText("Thinking...")
        else:
            self.textbox.setPlaceholderText("Enter Text...")

    # シグナル宣言。シグナルは通知そのもの。
    sended = Signal(str)
