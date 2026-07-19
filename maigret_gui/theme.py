DARK_QSS = """
QWidget {
    background: #0e1117;
    color: #e7ecf5;
    font-size: 13px;
}

QMainWindow {
    background: #0b0f15;
}

QGroupBox {
    border: 1px solid #2a3445;
    border-radius: 12px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #8db4ff;
}

QLineEdit,
QPlainTextEdit,
QSpinBox,
QComboBox {
    background: #141a22;
    border: 1px solid #2b3445;
    border-radius: 8px;
    padding: 7px 9px;
    selection-background-color: #4f83ff;
}

QPushButton {
    background: #18202d;
    border: 1px solid #314056;
    border-radius: 8px;
    padding: 8px 14px;
}

QPushButton:hover {
    background: #212b3a;
}

QPushButton:disabled {
    color: #78849b;
    background: #12161d;
    border-color: #222a37;
}

QPushButton#primaryButton {
    background: #2d66ff;
    border-color: #2d66ff;
    color: white;
    font-weight: 700;
}

QPushButton#primaryButton:hover {
    background: #4477ff;
}

QPushButton#dangerButton {
    background: #40212a;
    border-color: #6d2e3e;
    color: #ffdbe3;
}

QPushButton#dangerButton:hover {
    background: #562a38;
}

QTableWidget {
    background: #0f131a;
    alternate-background-color: #121722;
    gridline-color: #242d3b;
    selection-background-color: #27477d;
    selection-color: #ffffff;
    border: 1px solid #263043;
    border-radius: 10px;
}

QHeaderView::section {
    background: #1b2431;
    color: #d7e0ee;
    padding: 8px;
    border: 0px;
    border-bottom: 1px solid #2a3445;
}

QProgressBar {
    background: #141a22;
    border: 1px solid #2b3445;
    border-radius: 8px;
    text-align: center;
}

QProgressBar::chunk {
    border-radius: 8px;
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 #2d66ff, stop: 1 #62d0ff);
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
}
"""

LIGHT_QSS = """
QWidget {
    background: #f4f7fb;
    color: #142033;
    font-size: 13px;
}

QMainWindow {
    background: #eef3f9;
}

QGroupBox {
    border: 1px solid #cdd8e6;
    border-radius: 12px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #355b9c;
}

QLineEdit,
QPlainTextEdit,
QSpinBox,
QComboBox {
    background: white;
    border: 1px solid #c2cfde;
    border-radius: 8px;
    padding: 7px 9px;
    selection-background-color: #7ca4ff;
}

QPushButton {
    background: white;
    border: 1px solid #c2cfde;
    border-radius: 8px;
    padding: 8px 14px;
}

QPushButton:hover {
    background: #eaf1fb;
}

QPushButton:disabled {
    color: #7d8a9d;
    background: #f0f4f9;
}

QPushButton#primaryButton {
    background: #2d66ff;
    border-color: #2d66ff;
    color: white;
    font-weight: 700;
}

QPushButton#primaryButton:hover {
    background: #4477ff;
}

QPushButton#dangerButton {
    background: #ffeef2;
    border-color: #efbcc9;
    color: #912f4a;
}

QPushButton#dangerButton:hover {
    background: #ffdce4;
}

QTableWidget {
    background: white;
    alternate-background-color: #f7fafc;
    gridline-color: #d8e1ed;
    selection-background-color: #dbe7ff;
    selection-color: #142033;
    border: 1px solid #cdd8e6;
    border-radius: 10px;
}

QHeaderView::section {
    background: #e8eef6;
    color: #22324b;
    padding: 8px;
    border: 0px;
    border-bottom: 1px solid #cdd8e6;
}

QProgressBar {
    background: white;
    border: 1px solid #c2cfde;
    border-radius: 8px;
    text-align: center;
}

QProgressBar::chunk {
    border-radius: 8px;
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 #2d66ff, stop: 1 #62d0ff);
}
"""
