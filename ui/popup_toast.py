from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QGraphicsDropShadowEffect, QPushButton, QApplication,
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor, QFontMetrics


class PopupToast(QWidget):
    """Frameless popup that appears at the center of the screen to show kanji readings."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self._build_ui()
        self._duration_ms = 7000
        self._fade_timer = QTimer(self)
        self._fade_timer.setSingleShot(True)
        self._fade_timer.timeout.connect(self._start_fade_out)
        self.setMouseTracking(True)

    def _build_ui(self):
        self._container = QWidget(self)
        self._container.setObjectName("toast_container")
        self._container.setStyleSheet(
            """
            #toast_container {
                background-color: #ffffff;
                border: 1px solid #d0d5dd;
                border-radius: 12px;
            }
            """
        )

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 60))
        self._container.setGraphicsEffect(shadow)

        container_layout = QVBoxLayout(self._container)
        container_layout.setContentsMargins(24, 14, 24, 18)
        container_layout.setSpacing(4)

        # Top row with close button
        top_row = QHBoxLayout()
        top_row.addStretch()
        self._close_btn = QPushButton("\u2715")
        self._close_btn.setFixedSize(28, 28)
        self._close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._close_btn.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                color: #9ca3af;
                border: none;
                border-radius: 14px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f3f4f6;
                color: #1a1a1a;
            }
            """
        )
        self._close_btn.clicked.connect(self._dismiss)
        top_row.addWidget(self._close_btn)
        container_layout.addLayout(top_row)

        self._original_label = QLabel()
        self._original_label.setFont(QFont("Yu Gothic UI", 26, QFont.Weight.Bold))
        self._original_label.setStyleSheet("color: #1a1a1a;")
        self._original_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._original_label.setWordWrap(True)

        self._katakana_label = QLabel()
        self._katakana_label.setFont(QFont("Yu Gothic UI", 16))
        self._katakana_label.setStyleSheet("color: #2563eb;")
        self._katakana_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._katakana_label.setWordWrap(True)

        self._romaji_label = QLabel()
        self._romaji_label.setFont(QFont("Segoe UI", 13))
        self._romaji_label.setStyleSheet("color: #6b7280; font-style: italic;")
        self._romaji_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._romaji_label.setWordWrap(True)

        self._english_label = QLabel()
        self._english_label.setFont(QFont("Segoe UI", 12))
        self._english_label.setStyleSheet("color: #059669; font-weight: bold;")
        self._english_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._english_label.setWordWrap(True)

        container_layout.addWidget(self._original_label)
        container_layout.addWidget(self._katakana_label)
        container_layout.addWidget(self._romaji_label)
        container_layout.addWidget(self._english_label)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.addWidget(self._container)

    def _measure_text_width(self, label: QLabel) -> int:
        fm = QFontMetrics(label.font())
        return fm.horizontalAdvance(label.text())

    def show_kanji(self, original: str, katakana: str, romaji: str, english: str = "", duration_ms: int = 7000):
        self._duration_ms = duration_ms
        self._original_label.setText(original)
        self._katakana_label.setText(katakana)
        self._romaji_label.setText(romaji)
        self._english_label.setText(english if english else "")

        self.setMinimumSize(0, 0)
        self.setMaximumSize(16777215, 16777215)

        screen = QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.availableGeometry()
        max_w = int(geo.width() * 0.80)
        padding = 24 + 24 + 10 + 10  # container margins + outer margins

        widest = max(
            self._measure_text_width(self._original_label),
            self._measure_text_width(self._katakana_label),
            self._measure_text_width(self._romaji_label),
            self._measure_text_width(self._english_label),
        )
        desired_w = min(widest + padding + 40, max_w)
        desired_w = max(desired_w, 320)

        self.setFixedWidth(desired_w)
        QApplication.processEvents()
        self.adjustSize()
        QApplication.processEvents()

        h = max(self.sizeHint().height(), self.height(), 160)
        max_h = int(geo.height() * 0.60)
        h = min(h, max_h)

        self.setFixedSize(desired_w, h)

        x = geo.x() + (geo.width() - desired_w) // 2
        y = geo.y() + (geo.height() - h) // 2
        self.move(x, y)

        self.setWindowOpacity(1.0)
        self.show()
        self.raise_()
        self._fade_timer.start(duration_ms)

    def enterEvent(self, event):
        self._fade_timer.stop()
        if hasattr(self, "_anim") and self._anim.state() == QPropertyAnimation.State.Running:
            self._anim.stop()
            self.setWindowOpacity(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._fade_timer.start(self._duration_ms)
        super().leaveEvent(event)

    def _dismiss(self):
        self._fade_timer.stop()
        self.hide()

    def _start_fade_out(self):
        self._anim = QPropertyAnimation(self, b"windowOpacity")
        self._anim.setDuration(600)
        self._anim.setStartValue(1.0)
        self._anim.setEndValue(0.0)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._anim.finished.connect(self.hide)
        self._anim.start()
