"""Main window for the Maigret GUI."""

from __future__ import annotations

from typing import Dict, List

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .export import export_csv, export_json
from .worker import MaigretSearchWorker

STATUS_COLORS = {
    "Claimed": "#2ecc71",
    "Available": "#7f8c8d",
    "Unknown": "#e74c3c",
    "Illegal": "#e67e22",
}

DARK_STYLESHEET = """
QWidget { background-color: #1e1e1e; color: #e0e0e0; }
QLineEdit, QSpinBox, QComboBox { background-color: #2b2b2b; border: 1px solid #444; padding: 4px; }
QTableWidget { background-color: #232323; gridline-color: #3a3a3a; }
QHeaderView::section { background-color: #2b2b2b; color: #e0e0e0; padding: 4px; border: 1px solid #3a3a3a; }
QPushButton { background-color: #333; border: 1px solid #555; padding: 6px 12px; }
QPushButton:hover { background-color: #3d3d3d; }
QPushButton:disabled { color: #777; }
QProgressBar { border: 1px solid #444; text-align: center; }
QProgressBar::chunk { background-color: #2ecc71; }
QGroupBox { border: 1px solid #444; margin-top: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Maigret GUI")
        self.resize(1000, 700)

        self.worker: MaigretSearchWorker | None = None
        self.rows: List[Dict] = []
        self._dark_mode = False

        self._build_ui()

    # ---------------------------------------------------------------- UI

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addLayout(self._build_input_row())
        layout.addWidget(self._build_options_group())
        layout.addLayout(self._build_action_row())

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Username", "Site", "Status", "URL"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self._open_link)
        layout.addWidget(self.table)

        layout.addLayout(self._build_export_row())

        self.status_label = QLabel("Ready.")
        layout.addWidget(self.status_label)

    def _build_input_row(self):
        row = QHBoxLayout()
        row.addWidget(QLabel("Username(s):"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("e.g. johndoe, jane_doe (comma-separated for multiple)")
        row.addWidget(self.username_input)
        return row

    def _build_options_group(self):
        group = QGroupBox("Search options")
        row = QHBoxLayout(group)

        row.addWidget(QLabel("Sites:"))
        self.site_mode = QComboBox()
        self.site_mode.addItems(["Top 500 popular", "All sites (3000+)", "Custom count"])
        self.site_mode.currentIndexChanged.connect(self._on_site_mode_changed)
        row.addWidget(self.site_mode)

        self.custom_count = QSpinBox()
        self.custom_count.setRange(1, 5000)
        self.custom_count.setValue(500)
        self.custom_count.setEnabled(False)
        row.addWidget(self.custom_count)

        row.addWidget(QLabel("Tags:"))
        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("optional, comma-separated e.g. photo,dating")
        row.addWidget(self.tags_input)

        row.addWidget(QLabel("Timeout (s):"))
        self.timeout_input = QSpinBox()
        self.timeout_input.setRange(1, 120)
        self.timeout_input.setValue(10)
        row.addWidget(self.timeout_input)

        self.parse_pages_checkbox = QCheckBox("Parse profile pages")
        self.parse_pages_checkbox.setToolTip(
            "Extract extra info (linked usernames/IDs) from found profile pages. Slower."
        )
        row.addWidget(self.parse_pages_checkbox)

        return group

    def _build_action_row(self):
        row = QHBoxLayout()
        self.start_button = QPushButton("Start search")
        self.start_button.clicked.connect(self._start_search)
        row.addWidget(self.start_button)

        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self._stop_search)
        self.stop_button.setEnabled(False)
        row.addWidget(self.stop_button)

        row.addStretch()

        self.dark_mode_checkbox = QCheckBox("Dark mode")
        self.dark_mode_checkbox.toggled.connect(self._toggle_dark_mode)
        row.addWidget(self.dark_mode_checkbox)

        return row

    def _build_export_row(self):
        row = QHBoxLayout()
        self.export_csv_button = QPushButton("Export CSV")
        self.export_csv_button.clicked.connect(self._export_csv)
        row.addWidget(self.export_csv_button)

        self.export_json_button = QPushButton("Export JSON")
        self.export_json_button.clicked.connect(self._export_json)
        row.addWidget(self.export_json_button)

        row.addWidget(QLabel("(only 'Claimed' results shown by default is a future toggle)"))
        row.addStretch()
        return row

    # ------------------------------------------------------------ actions

    def _on_site_mode_changed(self, index: int):
        self.custom_count.setEnabled(self.site_mode.currentText() == "Custom count")

    def _toggle_dark_mode(self, checked: bool):
        self._dark_mode = checked
        self.setStyleSheet(DARK_STYLESHEET if checked else "")

    def _parse_usernames(self) -> List[str]:
        raw = self.username_input.text().strip()
        return [u.strip() for u in raw.split(",") if u.strip()]

    def _parse_tags(self) -> List[str]:
        raw = self.tags_input.text().strip()
        return [t.strip() for t in raw.split(",") if t.strip()]

    def _start_search(self):
        usernames = self._parse_usernames()
        if not usernames:
            QMessageBox.warning(self, "Missing input", "Enter at least one username.")
            return

        mode = self.site_mode.currentText()
        all_sites = mode == "All sites (3000+)"
        if mode == "Custom count":
            top_sites = self.custom_count.value()
        else:
            top_sites = 500

        self.table.setRowCount(0)
        self.rows = []
        self.progress_bar.setValue(0)
        self.status_label.setText("Loading site database...")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        self.worker = MaigretSearchWorker(
            usernames=usernames,
            top_sites=top_sites,
            all_sites=all_sites,
            tags=self._parse_tags(),
            timeout=self.timeout_input.value(),
            parse_pages=self.parse_pages_checkbox.isChecked(),
        )
        self.worker.started.connect(self._on_started)
        self.worker.progress.connect(self._on_progress)
        self.worker.result_ready.connect(self._on_result)
        self.worker.finished_ok.connect(self._on_finished)
        self.worker.failed.connect(self._on_failed)
        self.worker.start()

    def _stop_search(self):
        if self.worker is not None:
            self.status_label.setText("Stopping...")
            self.worker.request_stop()
        self.stop_button.setEnabled(False)

    def _on_started(self, total: int):
        self.progress_bar.setRange(0, max(total, 1))
        self.status_label.setText(f"Searching across {total} site checks...")

    def _on_progress(self, done: int, total: int):
        self.progress_bar.setRange(0, max(total, 1))
        self.progress_bar.setValue(done)

    def _on_result(self, payload: Dict):
        if payload.get("status") != "Claimed":
            # Still keep it for export, just don't clutter the table.
            self.rows.append(payload)
            return
        self.rows.append(payload)
        row_index = self.table.rowCount()
        self.table.insertRow(row_index)
        self.table.setItem(row_index, 0, QTableWidgetItem(payload["username"]))
        self.table.setItem(row_index, 1, QTableWidgetItem(payload["site_name"]))

        status_item = QTableWidgetItem(payload["status"])
        color = STATUS_COLORS.get(payload["status"])
        if color:
            status_item.setForeground(Qt.GlobalColor.green if payload["status"] == "Claimed" else Qt.GlobalColor.gray)
        self.table.setItem(row_index, 2, status_item)

        url_item = QTableWidgetItem(payload["url"])
        self.table.setItem(row_index, 3, url_item)

    def _on_finished(self, all_results: Dict):
        self.status_label.setText(f"Done. {len(self.rows)} results collected.")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def _on_failed(self, message: str):
        QMessageBox.critical(self, "Search failed", message)
        self.status_label.setText("Failed.")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def _open_link(self, row: int, column: int):
        item = self.table.item(row, 3)
        if item and item.text():
            QDesktopServices.openUrl(QUrl(item.text()))

    def _export_csv(self):
        if not self.rows:
            QMessageBox.information(self, "Nothing to export", "Run a search first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "maigret_results.csv", "CSV Files (*.csv)")
        if path:
            export_csv(self.rows, path)
            self.status_label.setText(f"Exported CSV to {path}")

    def _export_json(self):
        if not self.rows:
            QMessageBox.information(self, "Nothing to export", "Run a search first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export JSON", "maigret_results.json", "JSON Files (*.json)")
        if path:
            export_json(self.rows, path)
            self.status_label.setText(f"Exported JSON to {path}")
