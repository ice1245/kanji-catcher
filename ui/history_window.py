from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QLineEdit,
    QPushButton,
    QHeaderView,
    QMessageBox,
    QFileDialog,
    QAbstractItemView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor

import history_db


class HistoryWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kanji Catcher - History")
        self.setMinimumSize(680, 480)
        self._build_ui()
        self._apply_style()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        # Search bar
        search_row = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search kanji, katakana, or romaji...")
        self._search.textChanged.connect(self._load_data)
        search_row.addWidget(self._search)

        self._btn_export = QPushButton("Export CSV")
        self._btn_export.clicked.connect(self._export)
        search_row.addWidget(self._btn_export)

        self._btn_clear = QPushButton("Clear All")
        self._btn_clear.clicked.connect(self._clear_all)
        search_row.addWidget(self._btn_clear)

        root.addLayout(search_row)

        # Table
        self._table = QTableWidget()
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(["ID", "Kanji", "Katakana", "Romaji", "English", "Date"])
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._table.setColumnHidden(0, True)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

        # Delete selected
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._btn_delete = QPushButton("Delete Selected")
        self._btn_delete.clicked.connect(self._delete_selected)
        btn_row.addWidget(self._btn_delete)
        root.addLayout(btn_row)

    def _apply_style(self):
        self.setStyleSheet(
            """
            QWidget {
                background-color: #f8f9fb;
                color: #1a1a1a;
                font-family: "Segoe UI", "Yu Gothic UI";
            }
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #d0d5dd;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                color: #1a1a1a;
            }
            QLineEdit:focus { border-color: #2563eb; }
            QPushButton {
                background-color: #2563eb;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1d4ed8; }
            QPushButton:pressed { background-color: #1e40af; }
            QTableWidget {
                background-color: #ffffff;
                gridline-color: #e5e7eb;
                border: 1px solid #d0d5dd;
                border-radius: 6px;
                font-size: 13px;
                color: #1a1a1a;
            }
            QTableWidget::item { padding: 6px; }
            QTableWidget::item:selected { background-color: #dbeafe; color: #1e40af; }
            QHeaderView::section {
                background-color: #f1f5f9;
                color: #2563eb;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #d0d5dd;
                font-weight: bold;
                font-size: 12px;
            }
            """
        )

    def showEvent(self, event):
        super().showEvent(event)
        self._load_data()

    def _load_data(self):
        search = self._search.text().strip()
        rows = history_db.get_all(search)
        self._table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self._table.setItem(i, 0, QTableWidgetItem(str(r["id"])))
            self._table.setItem(i, 1, self._styled_item(r["original"], 16, bold=True))
            self._table.setItem(i, 2, self._styled_item(r["katakana"], 14))
            self._table.setItem(i, 3, self._styled_item(r["romaji"], 13))
            self._table.setItem(i, 4, self._styled_item(r.get("english", ""), 12))
            self._table.setItem(i, 5, QTableWidgetItem(r["created_at"]))

    @staticmethod
    def _styled_item(text: str, size: int, bold: bool = False) -> QTableWidgetItem:
        item = QTableWidgetItem(text)
        font = QFont("Yu Gothic UI", size)
        if bold:
            font.setBold(True)
        item.setFont(font)
        return item

    def _delete_selected(self):
        rows = set()
        for idx in self._table.selectedIndexes():
            rows.add(idx.row())
        for row in rows:
            item = self._table.item(row, 0)
            if item:
                history_db.delete_entry(int(item.text()))
        self._load_data()

    def _clear_all(self):
        reply = QMessageBox.question(
            self,
            "Clear History",
            "Delete all history entries?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            history_db.clear_all()
            self._load_data()

    def _export(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export History", "kanji_history.csv", "CSV Files (*.csv)"
        )
        if path:
            count = history_db.export_csv(path)
            QMessageBox.information(self, "Exported", f"Exported {count} entries to:\n{path}")
