import PySide6.QtWidgets
from PySide6.QtCore import Qt


class InputWindow(PySide6.QtWidgets.QWidget):
    def __init__(self):
        super().__init__()  # 初期化

        # サイズ宣言
        self.window_width = 300
        self.window_height = 60

        # ウィンドウ系
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint  # 最前面固定
        )
        self.setWindowTitle("Project White")  # ウィンドウ名変更

        # 色々宣言
        layout = PySide6.QtWidgets.QHBoxLayout()  # レイアウト宣言
        self.textbox = PySide6.QtWidgets.QLineEdit()  # テキストボックス
        self.textbox.setPlaceholderText("Enter Text...")  # 入力待ち文字
        self.button = PySide6.QtWidgets.QPushButton("Send")  # コマンドボタン

        self.setFixedSize(self.window_width, self.window_height)  # サイズ固定

        # ウィジェットに追加
        layout.addWidget(self.textbox)
        self.textbox.setClearButtonEnabled(True)  # テキストボックスの右に×を表示
        # もしSendされたらテキストボックスをクリア
        self.button.clicked.connect(lambda: self.textbox.clear())

        layout.addWidget(self.button)

        self.setLayout(layout)  # レイアウトを反映
