import sys

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget


class White(QMainWindow):  # 関数やメソッドをまとめて分かりやすく（クラス）
    # 初期化メソッド。勝手に最初に実行される。コンストラクタ。
    def __init__(self):  # selfは作られたオブジェクト（インスタンス）自身を指す。
        super().__init__()
        # 定義したクラスからインスタンスを作る。
        self.paint_widget = PaintWidget()
        # ウィンドウ系
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)  # タイトルバーを非表示

        # 描画関連
        self.setCentralWidget(self.paint_widget)  # インスタンスをウィンドウに配置する。

    # Qtのマウス押下イベント処理をオーバーライドして、クリック座標を保存する。
    def mousePressEvent(self, event):
        pos = event.position()

        # self.でインスタンス変数を宣言できる。同一のインスタンス内ならどこでも使える。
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
            # *を付けることでタプル（不変である複数の値をまとめて保持するデータ型）を展開できる。とっても便利。
            self.move(*self.calc_moved_pos())

    def keyPressEvent(self, event):  # ESCで閉じられるように。

        # 押されてるキーを取得して、それとESCキーの定数を比較して一致したら閉じる。それ以外ならそのまま処理。
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


# 描画系のクラス定義
class PaintWidget(QWidget):
    def paintEvent(self, event):

        painter = QPainter(self)  # QPainterを初期化

        starting_point = (  # 描画座標をタプルで定義
            QPoint(40, 0),
            QPoint(80, 40),
            QPoint(40, 80),
            QPoint(0, 40),
        )

        painter.setPen(QPen(QColor("black"), 2))  # ペン色と太さの設定
        painter.setBrush(QColor("white"))  # 塗りつぶし色の設定

        painter.drawPolygon(starting_point)  # タプルをもとに描画


app = QApplication(sys.argv)
window = White()

window.setFixedSize(80, 80)  # ウィンドウサイズを80px四方に固定。
window.show()
sys.exit(app.exec())  # イベントループの開始。
