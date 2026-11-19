import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QWidget


# 関数やメソッドをまとめて分かりやすく（クラス）
class White(QWidget):
    # 初期化メソッド。勝手に最初に実行される。コンストラクタ。
    def __init__(self):  # selfは作られたオブジェクト（インスタンス）自身を指す。
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

    # Qtのマウス押下イベント処理をオーバーライドして、クリック座標を保存する。
    def mousePressEvent(self, event):
        pos = event.position()

        # self.でインスタンス変数を宣言できる。インスタンス内ならどこでも使える。
        self.clicked_x = pos.x()
        self.clicked_y = pos.y()

    # そのままself.moveしてしまうと、ウィンドウ座標の0,0を中心にドラッグしてしまう。
    # だから、最初にクリックした位置を保存してその分だけ0,0から補正しないといけない。
    # クリックした位置は0,0＋クリックした座標。
    # だからドラッグして0,0を中心にドラッグしようとする前に-クリックした座標をして補正。
    # これで最初にクリックした位置を中心としてドラッグできる
    def calc_moved_pos(self):
        moved_x, moved_y = (
            self.now_x - self.clicked_x,
            self.now_y - self.clicked_y,
        )
        return moved_x, moved_y

    # マウスが動いてるときスクリーン座標を保存する。
    def mouseMoveEvent(self, event):
        global_pos = event.globalPosition()

        # メソッドを実行するには()が必要。無いと関数自体を引っ張ってくる。
        self.now_x = global_pos.x()
        self.now_y = global_pos.y()

        # マウスがクリックされている=ドラッグ中だけ移動処理。
        if event.buttons() & Qt.MouseButton.LeftButton:
            # *を付けることでタプル（複数の値を同時に受け渡すやつ）を展開できる。とっても便利。
            self.move(*self.calc_moved_pos())

    def keyPressEvent(self, event):  # ESCで閉じられるように。

        # 押されてるキーを取得して、それとESCキーの定数を比較して一致したら閉じる。それ以外ならそのまま処理。
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


# 変数にして分かりやすく
app = QApplication(sys.argv)
window = White()

window.setFixedSize(80, 80)  # ウィンドウサイズを80px四方に固定。
window.show()
sys.exit(app.exec())  # イベントループの開始。
