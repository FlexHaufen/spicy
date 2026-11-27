
from PySide6.QtCore import QPointF
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QLabel, QMainWindow

import spicy.config as cfg
from spicy.UI.canvas import CanvasView, CircuitScene


class MainWindow(QMainWindow):

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(cfg.PROJECT_NAME)
        #self.resize(1200, 800)

        self.scene = CircuitScene(self)
        self.view = CanvasView(self.scene, self)
        self.setCentralWidget(self.view)

        self._pos_label = QLabel()
        self._zoom_label = QLabel()
        self.statusBar().addPermanentWidget(self._pos_label)
        self.statusBar().addPermanentWidget(self._zoom_label)
        self.view.cursor_moved.connect(self.__on_cursor_moved)
        self.view.zoom_changed.connect(self.__on_zoom_changed)
        self.__on_cursor_moved(QPointF(0, 0))
        self.__on_zoom_changed(self.view.zoom)

        self.__create_menu()

    def __create_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        quit_action = QAction("&Quit", self, shortcut=QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        view_menu = self.menuBar().addMenu("&View")
        for text, shortcut, slot in (
            ("Zoom &In", QKeySequence.StandardKey.ZoomIn, lambda: self.view.set_zoom(self.view.zoom * 1.25)),
            ("Zoom &Out", QKeySequence.StandardKey.ZoomOut, lambda: self.view.set_zoom(self.view.zoom / 1.25)),
            ("&Reset View", QKeySequence("Ctrl+0"), self.view.reset_view),
        ):
            action = QAction(text, self, shortcut=shortcut)
            action.triggered.connect(slot)
            view_menu.addAction(action)

        grid_action = QAction("Show &Grid", self, shortcut=QKeySequence("G"), checkable=True, checked=True)
        grid_action.toggled.connect(self.__set_grid_visible)
        view_menu.addAction(grid_action)

    def __set_grid_visible(self, visible: bool) -> None:
        self.scene.show_grid = visible
        self.scene.update()

    def __on_cursor_moved(self, pos: QPointF) -> None:
        self._pos_label.setText(f"X: {pos.x():.0f}  Y: {pos.y():.0f}")

    def __on_zoom_changed(self, zoom: float) -> None:
        self._zoom_label.setText(f"{zoom * 100:.0f} %")
