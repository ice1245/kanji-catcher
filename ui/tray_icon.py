from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QPixmap, QPainter, QFont, QColor, QAction
from PySide6.QtCore import Qt

from ui.popup_toast import PopupToast
from ui.history_window import HistoryWindow
from clipboard_monitor import ClipboardMonitor
import history_db


def _create_default_icon() -> QIcon:
    """Generate a simple 'K' icon so the app works without an icon file."""
    pix = QPixmap(64, 64)
    pix.fill(QColor("#2563eb"))
    painter = QPainter(pix)
    painter.setPen(Qt.GlobalColor.white)
    painter.setFont(QFont("Segoe UI", 34, QFont.Weight.Bold))
    painter.drawText(pix.rect(), Qt.AlignmentFlag.AlignCenter, "漢")
    painter.end()
    return QIcon(pix)


class TrayIcon(QSystemTrayIcon):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self._app = app
        self._monitoring = True

        self.setIcon(_create_default_icon())
        self.setToolTip("Kanji Catcher - Monitoring clipboard")

        self._toast = PopupToast()
        self._history_win = HistoryWindow()

        self._build_menu()
        self._start_monitor()
        self.show()

    def _build_menu(self):
        menu = QMenu()
        menu.setStyleSheet(
            """
            QMenu {
                background-color: #ffffff;
                color: #1a1a1a;
                border: 1px solid #d0d5dd;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item { padding: 6px 24px; }
            QMenu::item:selected { background-color: #dbeafe; color: #1e40af; }
            """
        )

        self._toggle_action = QAction("Pause Monitoring", menu)
        self._toggle_action.triggered.connect(self._toggle_monitor)
        menu.addAction(self._toggle_action)

        menu.addSeparator()

        history_action = QAction("History", menu)
        history_action.triggered.connect(self._show_history)
        menu.addAction(history_action)

        menu.addSeparator()

        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    def _start_monitor(self):
        self._monitor = ClipboardMonitor()
        self._monitor.kanji_detected.connect(self._on_kanji)
        self._monitor.start()

    def _on_kanji(self, original: str, katakana: str, romaji: str, english: str):
        history_db.add_entry(original, katakana, romaji, english)
        self._toast.show_kanji(original, katakana, romaji, english)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_history()

    def _show_history(self):
        self._history_win.show()
        self._history_win.raise_()
        self._history_win.activateWindow()

    def _toggle_monitor(self):
        if self._monitoring:
            self._monitor.stop()
            self._toggle_action.setText("Resume Monitoring")
            self.setToolTip("Kanji Catcher - Paused")
        else:
            self._start_monitor()
            self._toggle_action.setText("Pause Monitoring")
            self.setToolTip("Kanji Catcher - Monitoring clipboard")
        self._monitoring = not self._monitoring

    def _quit(self):
        self._monitor.stop()
        self._app.quit()
