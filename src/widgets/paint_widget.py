from PySide6.QtCore import QPoint
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ..controllers.config_controller import load_config


class PaintWidget(QWidget):  # 描画系のクラス定義
    def __init__(self, char_size, margin):  # コンストラクタ。使う変数を定義したい。
        super().__init__()

        # 使う色々な変数に初期値を代入していく。

        self.char_size = char_size
        self.margin = margin

        self.float_offset = 0

    def paintEvent(self, event):  # Qtの描画更新をオーバーライドしてWhiteを描画
        painter = QPainter(self)  # painter初期化。同じ描画イベントにではこれを共有。
        # アンチエイリアスを有効に
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # ホバーさせるために計算された値に移動
        painter.translate(0, self.float_offset)

        # 体の描画
        self.draw_body(painter, self.char_size)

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

    def hover_move(self, offset):  # hoverloopで更新された値をpaintEvent側に橋渡しする。

        self.float_offset = offset
        self.update()
