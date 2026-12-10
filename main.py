import sys

from PySide6.QtWidgets import QApplication

from src.windows.white import White


def main():
    app = QApplication(sys.argv)
    window = White()  # インスタンス生成
    window.show()
    sys.exit(app.exec())  # イベントループの開始。


if __name__ == "__main__":
    main()
