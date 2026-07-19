"""Entry point for Maigret GUI."""

import sys

from PyQt6.QtWidgets import QApplication

from maigret_gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
