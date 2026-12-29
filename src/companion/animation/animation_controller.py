import math
import random
import time

from PySide6.QtCore import QTimer

from ...utils.config_controller import load_config


class AnimationController:  # キャラクターのアニメーションタイミングと状態を管理したい。
    def __init__(self, paint_widget):
        self.paint_widget = paint_widget  # 紐づけ
        self.start_time = time.monotonic()  # 文字通り

        # ホバーの周期を管理するタイマー設定
        self.hover_timer = QTimer(self.paint_widget)

        # 間隔を設定。減らすとタイマーの発火頻度が上がる。（事実上fps向上
        hover_interval = load_config("animation", "hover_interval")
        self.hover_timer.setInterval(hover_interval)

        # 間隔だけ時間が経ったらhover_loopを呼び出して値を更新する。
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
        power = load_config(
            "animation", "hover_power"
        )  # 動きの強度。どれくらい上下に移動するか
        period = load_config(
            "animation", "hover_period"
        )  # 浮遊速度。何秒周期で動くか。

        # 現在時間から開始時間を引いて経過時間を求める。
        elapsed_time = time.monotonic() - self.start_time

        # sinは角度に応じて-1~1の値を返す。また、tauは一週分の角度を返す定数。
        # tauはsinで使いやすい値にするために使う。tauは2pi。1piだと半周。
        # elapsed_time / periodは経過時間が周期の何倍になったか。1で1週。
        # powerがこの計算式でマイナスなのはQtの座標系が下への移動を＋、上への移動を－とするためその補正。
        offset = -power * math.sin(math.tau * elapsed_time / period)
        self.paint_widget.hover_move(offset)
