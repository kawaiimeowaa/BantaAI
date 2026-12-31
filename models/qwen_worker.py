from PySide6.QtCore import QObject, Signal, Slot, QThread
from models.qwen import QwenEngine # импортирую движок квена

class QwenWorker(QObject):
    model_loaded = Signal()
    response_ready = Signal(str)
    error_occurred = Signal(str)

    def __init__(self):
        super().__init__()
        self.engine = None

        # грузим движок
    @Slot() # регистрация метода в Qt
    def load_model(self):
        # обработка ошибок
        try:
            self.engine = QwenEngine()
            self.model_loaded.emit() # метод emit отправляет сигнал

        except Exception as error:
            self.error_occurred.emit(str(error))

    # генерация ответов
    @Slot(str)
    def generate_response(self, user_text):

        if self.engine is None:
            return

        try:
            response = self.engine.generate_response(user_text)
            self.response_ready.emit(response)
        except Exception as error:
            self.error_occurred.emit(str(error))
