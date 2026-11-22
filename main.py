import random
import sys

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget


class White(QMainWindow):  # 関数やメソッドをまとめて分かりやすく（クラス）
    # 初期化メソッド。勝手に最初に実行される。コンストラクタ。
    def __init__(self):  # selfは作られたオブジェクト（インスタンス）自身を指す。
        super().__init__()

        # キャラクター状態の定義
        self.window_size = 80
        self.margin = 0
        self.char_size = self.window_size - self.margin * 2

        # 定義したクラスからインスタンスを作る。
        self.paint_widget = PaintWidget(self.char_size, self.margin)
        self.animation_controller = AnimationController(self.paint_widget)

        # ウィンドウ系
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint  # 最前面固定
            | Qt.WindowType.FramelessWindowHint  # タイトルバーを非表示
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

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
    def __init__(self, char_size, margin):  # コンストラクタ。使う変数を定義したい。
        super().__init__()

        self.char_size = char_size
        self.margin = margin

        self.is_open_left = True
        self.is_open_right = True

        self.is_using_left = False
        self.is_using_right = False

    def paintEvent(self, event):
        painter = QPainter(self)  # painter初期化。同じ描画イベントにではこれを共有。
        # アンチエイリアスを有効に
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.draw_body(painter, self.char_size)
        self.draw_eyes(painter, "left")
        self.draw_eyes(painter, "right")

    def draw_body(self, painter, char_size):

        self.char_half = int(char_size // 2)
        self.center = int(self.height() // 2)

        starting_point = (  # ひし形の頂点をタプルで管理
            QPoint(self.center, self.margin),  # 上
            QPoint(self.center + self.char_half, self.center),  # 右
            QPoint(self.center, self.center + self.char_half),  # 下
            QPoint(self.margin, self.center),  # 左
        )

        painter.setPen(QPen(QColor("black"), 1.5))  # ペン色と太さの設定

        painter.setBrush(QColor("white"))  # 塗りつぶし色の設定

        painter.drawPolygon(starting_point)  # タプルをもとに描画

    def draw_eyes(self, painter, pos):

        painter.setPen(QPen(QColor("black"), 3))  # ペン色と太さの設定

        # 各状態の目の起点、終点を二重タプルで管理。
        eye_margin = 10
        eye_height = 10
        eye_len = 9
        close_eye_inset = 1

        eye_left = self.center - eye_margin
        eye_right = self.center + eye_margin

        eye_top = self.center - eye_height
        eye_bottom = eye_top + eye_len

        left_eye_pos = ((eye_left, eye_top), (eye_left, eye_bottom))

        close_left_eye_pos = (
            (
                eye_left - eye_len // 2 + close_eye_inset,
                (eye_top + eye_bottom) // 2,
            ),
            (
                eye_left + eye_len // 2 - close_eye_inset,
                (eye_top + eye_bottom) // 2,
            ),
        )

        right_eye_pos = ((eye_right, eye_top), (eye_right, eye_bottom))

        close_right_eye_pos = (
            (
                eye_right - eye_len // 2 + close_eye_inset,
                (eye_top + eye_bottom) // 2,
            ),
            (
                eye_right + eye_len // 2 - close_eye_inset,
                (eye_top + eye_bottom) // 2,
            ),
        )

        # 引数に応じて返すタプルを選択。
        if pos == "left":
            if self.is_open_left:
                draw = left_eye_pos
            else:
                draw = close_left_eye_pos

        elif pos == "right":
            if self.is_open_right:
                draw = right_eye_pos
            else:
                draw = close_right_eye_pos

        (start_x, start_y), (end_x, end_y) = draw  # タプルを展開
        painter.drawLine(start_x, start_y, end_x, end_y)  # 描画

    # 指定された方向の目が使用可能か確認（TF)
    def can_blink(self, position):
        if position == "left":
            return not self.is_using_left

        elif position == "right":
            return not self.is_using_right

        elif position == "both":
            return not (self.is_using_left or self.is_using_right)

        return False

    def use_eye(self, position):
        if self.can_blink(position):
            if position == "left":
                self.is_using_left = True
                return True

            elif position == "right":
                self.is_using_right = True
                return True

            elif position == "both":
                self.is_using_right = True
                self.is_using_left = True
                return True
        return False

    def blink_done(self, position):
        if position == "left":
            # 目を使い終わった（処理終了）なので使用中を撤廃
            self.is_using_left = False
        elif position == "right":
            # 目を使い終わった（処理終了）なので使用中を撤廃
            self.is_using_right = False

        elif position == "both":
            # 目を使い終わった（処理終了）なので使用中を撤廃
            self.is_using_left = False
            self.is_using_right = False

    def blink(self, position):

        def switch_is_open():  # 目の状態を反転させる。a = not aで反転。
            if position == "left":
                self.is_open_left = not self.is_open_left
                self.update()
            elif position == "right":
                self.is_open_right = not self.is_open_right
                self.update()

            elif position == "both":
                self.is_open_left = not self.is_open_left
                self.is_open_right = not self.is_open_right
                self.update()

        def undo():
            # 目の状態を反転させるswitch_is_openを呼んで目の状態を戻す
            switch_is_open()
            self.blink_done(position)

        if self.use_eye(position):
            switch_is_open()  # 瞬きする(目の状態を反転)
            QTimer.singleShot(500, undo)  # 目の状態を元に戻す（反転を反転)


# キャラクターのアニメーションタイミングと状態を管理したい。
class AnimationController:
    def __init__(self, paint_widget):
        self.paint_widget = paint_widget
        self.blink_loop()

    def blink_loop(self):
        rng = random.randint(3000, 10000)
        self.paint_widget.blink("both")
        QTimer.singleShot(rng, self.blink_loop)


app = QApplication(sys.argv)
window = White()

window.setFixedSize(
    window.window_size, window.window_size
)  # ウィンドウサイズを80px四方に固定。
window.show()
sys.exit(app.exec())  # イベントループの開始。
