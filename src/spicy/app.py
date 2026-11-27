import sys

from PySide6.QtWidgets import QApplication

from spicy.log import log
from spicy.UI.main_window import MainWindow


class Spicy:
    """Owns the Qt application and the main window."""

    def __init__(self) -> None:
        log.info("Initializing spicy...")
        self.__qt_app = QApplication.instance() or QApplication(sys.argv)
        self.__window = MainWindow()

    def run(self) -> int:
        """Shows the main window and runs the Qt event loop. Returns the exit code."""
        self.__window.show()
        exit_code = self.__qt_app.exec()
        log.info("Terminating spicy...")
        return exit_code
