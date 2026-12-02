from PySide6.QtCore import Slot


class MessageController:
    @Slot(str)
    def message_handler(self, message):
        print(message)
