import sys

from PySide6.QtWidgets import QApplication

from src.companion.lauro import Lauro


def main():
    app = QApplication(sys.argv)
    window = Lauro()  # インスタンス生成
    window.show()
    sys.exit(app.exec())  # イベントループの開始。


if __name__ == "__main__":
    main()
