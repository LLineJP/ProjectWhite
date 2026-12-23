from PySide6.QtCore import QPoint, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ..controllers.config_controller import load_config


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
        outline_color, body_color, outline_thickness = load_config(
            "character", "outline_color", "body_color", "outline_thickness"
        )

        self.char_half = int(char_size // 2)
        self.center = int(self.height() // 2)

        starting_point = (  # ひし形の頂点をタプルで管理
            QPoint(self.center, self.margin),  # 上
            QPoint(self.center + self.char_half, self.center),  # 右
            QPoint(self.center, self.center + self.char_half),  # 下
            QPoint(self.margin, self.center),  # 左
        )

        painter.setPen(
            QPen(QColor(outline_color), outline_thickness)
        )  # ペン色と太さの設定

        painter.setBrush(QColor(body_color))  # 塗りつぶし色の設定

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
