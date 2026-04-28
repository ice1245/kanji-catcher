import sys
from PySide6.QtWidgets import QApplication
from ui.tray_icon import TrayIcon


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("Kanji Catcher")

    tray = TrayIcon(app)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
