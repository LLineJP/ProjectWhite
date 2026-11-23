import math
import random
import sys
import time

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget


class White(QMainWindow):  # 関数やメソッドをまとめて分かりやすく（クラス）
    # 初期化メソッド。勝手に最初に実行される。コンストラクタ。
    def __init__(self):  # selfは作られたオブジェクト（インスタンス）自身を指す。
        super().__init__()

        # キャラクター状態の定義
        self.window_size = 100
        self.margin = 15
        self.char_size = self.window_size - self.margin * 2

        # 定義したクラスからインスタンスを作る。
        self.paint_widget = PaintWidget(self.char_size, self.margin)
        self.animation_controller = AnimationController(self.paint_widget)

        # ウィンドウ系
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint  # 最前面固定
            | Qt.WindowType.FramelessWindowHint  # タイトルバーを非表示
        )
        self.setFixedSize(self.window_size, self.window_size)  # ウィンドウサイズ固定
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)  # 背景透過

        # 描画関連
        self.setCentralWidget(self.paint_widget)  # インスタンスをウィンドウに配置する。

    def mousePressEvent(self, event):
        # Qtのマウス押下イベント処理をオーバーライドして、クリック座標を保存する。
        # 11/22：後続の QWidget.move() が整数座標を要求するため、ここで整数化している。
        # なお個別に整数化するため下のやつで整数化している。
        pos = event.position()

        # self.でインスタンス変数を宣言できる。同一のインスタンス内ならどこでも使える。
        self.clicked_x = int(pos.x())
        self.clicked_y = int(pos.y())

    def calc_moved_pos(self):
        # そのままself.moveしてしまうと、ウィンドウ座標の0,0を中心にドラッグしてしまう。
        # だから、最初にクリックした位置を保存してその分だけ0,0から補正しないといけない。
        # クリックした位置は0,0＋クリックした座標。
        # だからドラッグして0,0を中心にドラッグしようとする前に-クリックした座標をして補正。
        # これで最初にクリックした位置を中心としてドラッグできる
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


class PaintWidget(QWidget):  # 描画系のクラス定義
    def __init__(self, char_size, margin):  # コンストラクタ。使う変数を定義したい。
        super().__init__()

        # 使う色々な変数に初期値を代入していく。

        self.char_size = char_size
        self.margin = margin

        self.is_open_left = True
        self.is_open_right = True

        self.is_using_left = False
        self.is_using_right = False

        self.float_offset = 0

    def paintEvent(self, event):  # Qtの描画更新をオーバーライドしてWhiteを描画
        painter = QPainter(self)  # painter初期化。同じ描画イベントにではこれを共有。
        # アンチエイリアスを有効に
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # ホバーさせるために計算された値に移動
        painter.translate(0, self.float_offset)

        # 体の描画
        self.draw_body(painter, self.char_size)

        # 両目の描画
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

    def can_blink(self, position):  # 指定された方向の目が使用可能か確認（TF)

        if position == "left":
            return not self.is_using_left

        elif position == "right":
            return not self.is_using_right

        elif position == "both":
            return not (self.is_using_left or self.is_using_right)

        return False

    def use_eye(self, position):  # 指定された目に使用中フラグを立てる。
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

    def blink_done(self, position):  # ↑を完了させフラグを降ろす。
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

    def hover_move(self, offset):  # hoverloopで更新された値をpaintEvent側に橋渡しする。

        self.float_offset = offset
        self.update()


class AnimationController:  # キャラクターのアニメーションタイミングと状態を管理したい。
    def __init__(self, paint_widget):
        self.paint_widget = paint_widget  # 紐づけ
        self.start_time = time.monotonic()  # 文字通り

        # ホバーの周期を管理するタイマー設定
        self.hover_timer = QTimer(self.paint_widget)
        # 間隔を設定。減らすとタイマーの発火頻度が上がる。（事実上fps向上
        self.hover_timer.setInterval(16)
        # 16ms経ったらhover_loopを呼び出して値を更新する。
        self.hover_timer.timeout.connect(self.hover_loop)
        # タイマーを開始する。
        self.hover_timer.start()

        self.blink_loop()

    def blink_loop(self):
        rng = random.randint(3000, 10000)
        self.paint_widget.blink("both")
        QTimer.singleShot(rng, self.blink_loop)

    def hover_loop(self):
        # この関数では計算のみを行う。なお、Qtimerによりこの処理は16ms周期≒fps60で行われる。
        power = 3  # 動きの強度。どれくらい上下に移動するか
        period = 3  # 浮遊速度。何秒周期で動くか。

        # 現在時間から開始時間を引いて経過時間を求める。
        elapsed_time = time.monotonic() - self.start_time

        # sinは角度に応じて-1~1の値を返す。また、tauは一週分の角度を返す定数。
        # tauはsinで使いやすい値にするために使う。tauは2pi。1piだと半周。
        # elapsed_time / periodは経過時間が周期の何倍になったか。1で1週。
        # powerがこの計算式でマイナスなのはQtの座標系が下への移動を＋、上への移動を－とするためその補正。
        offset = -power * math.sin(math.tau * elapsed_time / period)
        self.paint_widget.hover_move(offset)


def main():
    app = QApplication(sys.argv)
    window = White()  # インスタンス生成
    window.show()
    sys.exit(app.exec())  # イベントループの開始。


if __name__ == "__main__":
    main()
