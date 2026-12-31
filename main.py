import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Получаем путь к файлу стилей
    style_path = Path(__file__).resolve().parent / "gui" / "style.qss"

    # Загружаем стили интерфейса
    with open(style_path, "r", encoding="utf-8") as file:
        app.setStyleSheet(file.read())

    # Создаём и отображаем главное окно
    window = MainWindow()
    window.show()

    # Запускаем цикл обработки событий Qt
    sys.exit(app.exec())
