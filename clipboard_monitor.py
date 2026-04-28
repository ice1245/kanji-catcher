import pyperclip
from PySide6.QtCore import QThread, Signal

from kanji_processor import contains_japanese, convert_summary


class ClipboardMonitor(QThread):
    """Polls the system clipboard and emits a signal when new Japanese text appears."""

    kanji_detected = Signal(str, str, str, str)  # original, katakana, romaji, english

    def __init__(self, interval_ms: int = 500, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = True
        self._last_text = ""

    def run(self):
        try:
            self._last_text = pyperclip.paste() or ""
        except Exception:
            self._last_text = ""

        while self._running:
            self.msleep(self._interval_ms)
            try:
                current = pyperclip.paste() or ""
            except Exception:
                continue

            if current == self._last_text or not current.strip():
                continue

            self._last_text = current
            if contains_japanese(current):
                original, katakana, romaji, english = convert_summary(current.strip())
                if katakana:
                    self.kanji_detected.emit(original, katakana, romaji, english)

    def stop(self):
        self._running = False
        self.wait(2000)
