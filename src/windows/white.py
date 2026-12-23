from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow

from ..controllers.animation_controller import AnimationController
from ..controllers.config_controller import load_config
from ..controllers.message_controller import MessageController
from ..widgets.paint_widget import PaintWidget
from .input_window import InputWindow
from .output_window import OutputWindow


class White(QMainWindow):  # 関数やメソッドをまとめて分かりやすく（クラス）
    # 初期化メソッド。勝手に最初に実行される。コンストラクタ。
    def __init__(self):  # selfは作られたオブジェクト（インスタンス）自身を指す。
        super().__init__()

        # キャラクター状態の定義
        self.window_size, self.margin = load_config(
            "character", "window_size", "margin"
        )
        self.char_size = self.window_size - self.margin * 2

        self.is_closing = False

        # 定義したクラスからインスタンスを作る。
        self.paint_widget = PaintWidget(self.char_size, self.margin)
        self.animation_controller = AnimationController(self.paint_widget)
        self.input_window = InputWindow()
        self.output_window = OutputWindow()
        self.message_controller = MessageController()

        # inputとmessage_controllerをつなげる。
        self.input_window.sended.connect(self.message_controller.send_to_worker)
        self.output_window.pls_show_me.connect(self.show_output_window)

        # message_controllerとoutputをつなげる。
        self.message_controller.returned_message.connect(
            self.output_window.receive_message
        )
        self.message_controller.returned_chunk.connect(self.output_window.receive_chunk)

        self.message_controller.is_thinking.connect(self.input_window.thinking)

        self.message_controller.new_message_started.connect(
            self.output_window.new_message_started
        )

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

        if event.button() == Qt.MouseButton.RightButton:
            self.show_input_window()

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

    def show_input_window(self):
        margin = 50

        # ウィンドウを自分と中央揃え
        window_x = self.pos().x() + (self.width() - self.input_window.window_width) // 2

        # 上手い事余白を取ってウィンドウを下に表示
        window_y = self.pos().y() + self.input_window.height() + margin

        # ウィンドウを表示する前に移動。非表示でも移動できる。
        self.input_window.move(window_x, window_y)

        self.input_window.show()

    def show_output_window(self):  # TODO: バグってるんで後で直す。
        if self.is_closing:
            return
        margin = 50

        # ウィンドウを自分と中央揃え
        window_x = (
            self.pos().x() + (self.width() - self.output_window.window_width) // 2
        )

        # 上手い事余白を取ってウィンドウを上に表示
        window_y = self.pos().y() - self.output_window.height() - margin

        # ウィンドウを表示する前に移動。非表示でも移動できる。
        self.output_window.move(window_x, window_y)

        # ウィンドウを移動。
        # self.output_window.move(window_x, window_y)
        self.output_window.show()

    def closeEvent(self, event):
        self.is_closing = True
        self.message_controller.cleanup()
        self.input_window.close()
        self.output_window.close()
