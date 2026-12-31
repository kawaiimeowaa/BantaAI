import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from PySide6.QtGui import QPixmap, QPainter, QPainterPath, QIcon
from PySide6.QtCore import Qt, QEvent, QObject, QThread, Slot, Signal
from PySide6.QtWidgets import QPlainTextEdit, QScrollArea,  QSizePolicy
from models.qwen_worker import QwenWorker

class MainWindow(QMainWindow):
    request_response = Signal(str)

    def __init__(self):
        super().__init__()

        self.setWindowTitle("BantaAI")
        self.resize(1200, 800) # size

        # Центральный контейнер
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Горизонтальная компоновка тк сайдбар и чат ареа
        self.main_layout = QHBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.central_widget.setLayout(self.main_layout)

        # === САЙДБАР
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(250) # фиксим ширину сайдбара
        self.main_layout.addWidget(self.sidebar) # добавили сайдбар
        self.sidebar.setObjectName("sidebar") # цвет

        # компановка сайдбара
        self.sidebar_layout = QVBoxLayout()
        self.sidebar.setLayout(self.sidebar_layout)

        # тайтл сайдбара
        self.sidebar_title = QLabel("BantaAI")
        self.sidebar_layout.addWidget(self.sidebar_title) # добавляем заголовок

        # Получаем путь к иконке чиби-Банты
        icon_path = Path(__file__).resolve().parent.parent / "assets" / "chibi_banta.png"

        # Ставим иконку
        self.setWindowIcon(QIcon(str(icon_path)))

        # стилизация тайтла
        self.sidebar_title.setObjectName("sidebar_title")

        # кнопка New Chat
        self.new_chat_button = QPushButton("New Chat") # создание кнопки
        self.sidebar_layout.addWidget(self.new_chat_button) # add кнопку
        self.new_chat_button.setObjectName("new_chat_button")

        # тайтл Conversations
        self.conversation_title = QLabel("Conversations")
        self.sidebar_layout.addWidget(self.conversation_title)
        self.conversation_title.setObjectName("conversation_title")

        # === ЧАТ
        # чат ареа
        self.chat_area = QWidget()
        self.main_layout.addWidget(self.chat_area, 1) # добавили чат ареа
        self.chat_area.setObjectName("chat_area") # цвет

        # компоновка чата
        self.chat_layout = QVBoxLayout()
        self.chat_area.setLayout(self.chat_layout)

        # путь к аватару Банты
        avatar_path = Path(__file__).resolve().parent.parent / "assets" / "Banta_avatar_portrait.png"

        # загружаем аватар и стилизуем
        self.avatar_pixmap = QPixmap(str(avatar_path))
        self.avatar_pixmap = self.avatar_pixmap.scaled(
            180, 180,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        # Полотно для круглого аватара
        self.rounded_avatar = QPixmap(180, 180)
        self.rounded_avatar.fill(Qt.GlobalColor.transparent)

        # Инструмент рисования
        painter = QPainter(self.rounded_avatar)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Круглый контур
        path = QPainterPath()
        path.addEllipse(0, 0, 180, 180)

        # Ограничиваем область рисования
        painter.setClipPath(path)

        # Рисуем аватар внутри круга
        painter.drawPixmap(0, 0, self.avatar_pixmap)
        painter.end()

        # виджет аватара
        self.avatar_label = QLabel()
        self.avatar_label.setPixmap(self.rounded_avatar) # передаем изображение
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter) # центрируем аватар

        # приветствия Банты
        self.welcome_message = QWidget()
        self.welcome_layout = QVBoxLayout()
        self.welcome_message.setLayout(self.welcome_layout)

        # аватар Банты
        self.welcome_layout.addWidget(self.avatar_label)
        self.avatar_label.setObjectName("avatar_label")

        # Имя Банты
        self.banta_name = QLabel("Banta")
        self.banta_name.setAlignment(Qt.AlignmentFlag.AlignCenter) # центрируем имя Банты
        self.welcome_layout.addWidget(self.banta_name)
        self.banta_name.setObjectName("banta_name")

        # Описание Банты
        self.banta_subtitle = QLabel("Your personal Mommy AI assistant~")
        self.banta_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banta_subtitle.setObjectName("banta_subtitle")
        self.welcome_layout.addWidget(self.banta_subtitle)


        # поле чата
        self.message_input = QPlainTextEdit()
        self.message_input.installEventFilter(self)
        self.message_input.setFrameShape(QPlainTextEdit.Shape.NoFrame)
        self.message_input.setLineWidth(0)
        self.message_input.setPlaceholderText("Ask Banta..")
        self.message_input.setFixedHeight(100)
        self.message_input.setObjectName("message_input")

        # область ввода
        self.input_container = QWidget()
        self.input_container.setObjectName("input_container")

        # Компоновка контейнера
        self.input_layout = QVBoxLayout()
        self.input_container.setLayout(self.input_layout)

        # кнопка ввода
        self.input_layout.addWidget(self.message_input)

        # Компоновка кнопок
        self.button_layout = QHBoxLayout()
        self.button_layout.addStretch(1)

        # Добавляем компоновку кнопок
        self.input_layout.addLayout(self.button_layout)

        # ===QSCROLLAREA===

        self.message_area = QScrollArea()
        self.message_container = QWidget() # контейнер
        self.message_layout = QVBoxLayout()
        self.message_container.setLayout(self.message_layout)
        self.message_area.setWidget(self.message_container)
        self.message_area.setWidgetResizable(True)
        self.message_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.message_area.setObjectName("message_area")
        self.message_container.setObjectName("message_container")

        self.chat_stack = QStackedWidget()
        self.welcome_page = QWidget()
        self.welcome_page_layout = QVBoxLayout()
        self.welcome_page.setLayout(self.welcome_page_layout)

        # Разметка
        self.welcome_page_layout.addStretch(1)
        self.welcome_page_layout.addWidget(self.welcome_message)
        self.welcome_page_layout.addStretch(4)

        self.chat_stack.addWidget(self.welcome_page)
        self.chat_stack.addWidget(self.message_area)

        # Добавляем контейнер в чат
        self.chat_layout.addWidget(self.chat_stack, 1)
        self.chat_layout.addWidget(self.input_container)


        self.sidebar_layout.addStretch(1) # чтобы ничего не растягивалось

        # создание кнопки ввода
        self.send_button = QPushButton("↑")
        self.send_button.setFixedSize(40, 40)
        self.send_button.setObjectName("send_button")
        self.button_layout.addWidget(self.send_button)

        # связываем кнопку с отправкой сообщения
        self.send_button.clicked.connect(self.send_message)

        # кнопка настртоек на сайдбаре
        self.settings_button = QPushButton("Settings")
        self.sidebar_layout.addWidget(self.settings_button)
        self.settings_button.setObjectName("settings_button")

        # ===Создание рабочего потока нейросети
        self.model_thread = QThread()
        self.model_worker = QwenWorker()
        self.model_worker.moveToThread(self.model_thread)
        self.model_ready = False

        self.model_thread.started.connect(self.model_worker.load_model)

        # обработка успешной загрузки
        self.send_button.setEnabled(False)
        self.message_input.setEnabled(False)
        self.message_input.setPlaceholderText("Loading Banta")

        #подключаем сигналы
        self.model_worker.model_loaded.connect(self.on_model_loaded) # модель загружена
        self.model_worker.response_ready.connect(self.on_response_ready) # передача ответа модели
        self.request_response.connect(self.model_worker.generate_response) # передача ответа юзера
        self.model_worker.error_occurred.connect(self.on_model_error) # ошибка
        self.model_thread.finished.connect(self.model_worker.deleteLater) # остановка раб потока квена когда юзер закрывает Банту

        # Запуск рабочего потока нейросети
        self.model_thread.start()

    def send_message(self):

        if not self.send_button.isEnabled():
            return

        message  = self.message_input.toPlainText() # получение сообщение от юзера

        text = message.strip()

        empty_text = ""
        if text == empty_text:
            return

        self.chat_stack.setCurrentWidget(self.message_area)

        self.add_message(text, "user")

        self.request_response.emit(text)
        self.send_button.setEnabled(False)
        self.message_input.setEnabled(False)
        self.message_input.setPlaceholderText("Banta is thinking...")

        self.message_input.clear() # очистка сообщений


        # автоматическая прокрутка
        scrollbar = self.message_area.verticalScrollBar()

        scrollbar.setValue(scrollbar.maximum())

    def add_message(self, text, role):
        message_label = QLabel(text)
        message_label.setWordWrap(True)
        message_label.setMaximumWidth(800)

        if role == "user":
            message_label.setObjectName("user_message")
            self.message_layout.addWidget(message_label, 0, Qt.AlignmentFlag.AlignRight)
        elif role == "assistant":
            message_label.setObjectName("assistant_message")
            self.message_layout.addWidget(message_label, 0, Qt.AlignmentFlag.AlignLeft)

        # Применяем стили перед расчётом размеров
        message_label.ensurePolished()

        # Ограничиваем ширину сообщения до 800 пикселей
        width = min(message_label.sizeHint().width(), 800)

        # Рассчитываем высоту с учётом переноса текста
        height = message_label.heightForWidth(width)

        # Устанавливаем размеры сообщения
        message_label.setFixedSize(width, height)

    @Slot()
    def on_model_loaded(self):
        self.model_ready = True
        self.send_button.setEnabled(True)
        self.message_input.setEnabled(True)
        self.message_input.setPlaceholderText("Ask Banta...")

    @Slot(str)
    def on_response_ready(self, response):
        print("[Banta] Response:", response, flush=True)

        self.add_message(response, "assistant")
        self.send_button.setEnabled(True)
        self.message_input.setEnabled(True)
        self.message_input.setPlaceholderText("Ask Banta...")

    # вывод ошибки
    @Slot(str)
    def on_model_error(self, error):
        print("[Banta] Error:", error, flush=True) # выведет ошибку в cmd

        self.message_input.setPlaceholderText("Error: " + error)

        if self.model_ready:
            self.send_button.setEnabled(True)
            self.message_input.setEnabled(True)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched == self.message_input and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
                if not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                    self.send_message()
                    return True

        return super().eventFilter(watched, event)

    def closeEvent(self, event):
        self.model_thread.quit() # Запрашивает завершение потока
        self.model_thread.wait() # Ожидает завершения потока
        event.accept()           # Подтверждает закрытие потока(окна)

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # подгружаем qss для стилизации
    style_path = Path(__file__).resolve().parent / "style.qss"
    with open(style_path, "r", encoding="utf-8") as file:
        app.setStyleSheet(file.read())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
