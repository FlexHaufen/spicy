from PySide6.QtCore import QPointF, Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QKeySequence
from PySide6.QtWidgets import QMainWindow, QMenu

import spicy.config as cfg
from spicy.components.component_library import ComponentLibrary
from spicy.log import log
from spicy.UI.canvas_view import CanvasView
from spicy.UI.circuit_scene import CircuitScene
from spicy.UI.library_panel import LibraryPanel
from spicy.UI.status_bar import StatusBar


class MainWindow(QMainWindow):

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(cfg.PROJECT_NAME)
        #self.resize(1200, 800)

        self.__library = ComponentLibrary([cfg.BUILTIN_COMPONENT_DIR, cfg.USER_COMPONENT_DIR])

        self.__scene = CircuitScene(self)
        self.__view = CanvasView(self.__scene, self)
        self.setCentralWidget(self.__view)

        self.__library_panel = LibraryPanel(self.__library, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.__library_panel)

        self.__status_bar = StatusBar(self)
        self.setStatusBar(self.__status_bar)

        self.__connect_signals()
        self.__create_menus()

    def __connect_signals(self) -> None:
        self.__library_panel.component_activated.connect(self.__place_at_view_center)
        self.__view.component_dropped.connect(self.__place_component)
        self.__view.cursor_moved.connect(self.__status_bar.show_cursor_position)
        self.__view.zoom_changed.connect(self.__status_bar.show_zoom)

    # --- menus -----------------------------------------------------------------

    def __create_menus(self) -> None:
        self.__create_file_menu()
        self.__create_edit_menu()
        self.__create_view_menu()

    def __create_file_menu(self) -> None:
        menu = self.menuBar().addMenu("&File")
        self.__add_action(menu, "&Reload Component Library", self.__reload_library, "F5")
        self.__add_action(menu, "Open Component &Folder", self.__open_component_folder)
        menu.addSeparator()
        self.__add_action(menu, "&Quit", self.close, QKeySequence.StandardKey.Quit)

    def __create_edit_menu(self) -> None:
        menu = self.menuBar().addMenu("&Edit")
        self.__add_action(menu, "&Rotate", self.__scene.rotate_selected, "R")
        self.__add_action(menu, "&Delete", self.__scene.delete_selected, QKeySequence.StandardKey.Delete)

    def __create_view_menu(self) -> None:
        menu = self.menuBar().addMenu("&View")
        menu.addAction(self.__library_panel.toggleViewAction())
        menu.addSeparator()
        self.__add_action(menu, "Zoom &In", self.__view.zoom_in, QKeySequence.StandardKey.ZoomIn)
        self.__add_action(menu, "Zoom &Out", self.__view.zoom_out, QKeySequence.StandardKey.ZoomOut)
        self.__add_action(menu, "&Reset View", self.__view.reset_view, "Ctrl+0")

        grid_action = self.__add_action(menu, "Show &Grid", self.__set_grid_visible, "G")
        grid_action.setCheckable(True)
        grid_action.setChecked(self.__scene.grid_visible)

    def __add_action(self, menu: QMenu, text: str, slot, shortcut: str | QKeySequence.StandardKey | None = None) -> QAction:
        action = QAction(text, self)
        if shortcut is not None:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    # --- actions ---------------------------------------------------------------

    def __place_component(self, component_id: str, pos: QPointF) -> None:
        component = self.__library.get(component_id)
        if component is None:
            log.error(f"Unknown component '{component_id}'")
            return
        self.__scene.add_component(component, pos)

    def __place_at_view_center(self, component_id: str) -> None:
        self.__place_component(component_id, self.__view.center_position())

    def __reload_library(self) -> None:
        self.__library.reload()
        self.__library_panel.refresh()
        self.__status_bar.showMessage(f"Loaded {len(self.__library)} components", 3000)

    def __open_component_folder(self) -> None:
        cfg.USER_COMPONENT_DIR.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(cfg.USER_COMPONENT_DIR)))

    def __set_grid_visible(self, visible: bool) -> None:
        self.__scene.grid_visible = visible
