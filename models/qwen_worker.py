from PySide6.QtCore import QObject, Signal, Slot
from models.qwen import QwenEngine # импортирую движок квена

class QwenWorker(QObject):
    def __init__(self):
        super().__init__()
        self.engine = None
