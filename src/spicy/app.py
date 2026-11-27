import sys

from PySide6.QtWidgets import QApplication
from spicy.UI.main_window import MainWindow

from spicy.log import log


class Spicy:

    def __init__(self) -> None:
        log.info("Initializing spicy...")
        self.qt_app = QApplication.instance() or QApplication(sys.argv)
        self.window = MainWindow()

    def run(self) -> int:
        """Shows the main window and runs the Qt event loop. Returns the exit code."""
        self.window.show()
        code = self.qt_app.exec()
        log.info("Terminating spicy...")
        return code
