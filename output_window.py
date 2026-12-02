import PySide6.QtWidgets
from PySide6.QtCore import Qt


class OutputWindow(PySide6.QtWidgets.QWidget):
    def __init__(self):
        super().__init__()  # 初期化

        # サイズ宣言
        self.window_width = 300
        self.window_height = 60

        # ウィンドウ系
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint  # 最前面固定
        )
        self.setWindowTitle("Project White output")  # ウィンドウ名変更

        # 色々宣言
        layout = PySide6.QtWidgets.QHBoxLayout()  # レイアウト宣言

        self.setFixedSize(self.window_width, self.window_height)  # サイズ固定

        # ラベル宣言
        label = PySide6.QtWidgets.QLabel(self)

        layout.addWidget(label)

        # ラベルに文字を指定
        label.setText("")
        self.setLayout(layout)  # レイアウトを反映
