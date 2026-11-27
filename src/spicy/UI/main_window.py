from PySide6.QtCore import QPointF, Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QKeySequence
from PySide6.QtWidgets import QLabel, QMainWindow

import spicy.config as cfg
from spicy.log import log
from spicy.UI.canvas import CanvasView, CircuitScene, snap
from spicy.UI.component_item import ComponentItem
from spicy.UI.library_panel import LibraryPanel

from spicy.components.component_library import BUILTIN_DIR, ComponentLibrary



class MainWindow(QMainWindow):

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(cfg.PROJECT_NAME)
        #self.resize(1200, 800)

        self.scene = CircuitScene(self)
        self.view = CanvasView(self.scene, self)
        self.setCentralWidget(self.view)

        self.library = ComponentLibrary([BUILTIN_DIR, cfg.USER_COMPONENT_DIR])
        self.library_panel = LibraryPanel(self.library, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.library_panel)
        self.library_panel.component_activated.connect(self.__place_at_view_center)
        self.view.component_dropped.connect(self.add_component)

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
        reload_action = QAction("&Reload Component Library", self, shortcut=QKeySequence("F5"))
        reload_action.triggered.connect(self.__reload_library)
        file_menu.addAction(reload_action)
        folder_action = QAction("Open Component &Folder", self)
        folder_action.triggered.connect(self.__open_component_folder)
        file_menu.addAction(folder_action)
        file_menu.addSeparator()

        quit_action = QAction("&Quit", self, shortcut=QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        edit_menu = self.menuBar().addMenu("&Edit")
        rotate_action = QAction("&Rotate", self, shortcut=QKeySequence("R"))
        rotate_action.triggered.connect(self.__rotate_selected)
        edit_menu.addAction(rotate_action)
        delete_action = QAction("&Delete", self, shortcut=QKeySequence.StandardKey.Delete)
        delete_action.triggered.connect(self.__delete_selected)
        edit_menu.addAction(delete_action)

        view_menu = self.menuBar().addMenu("&View")
        view_menu.addAction(self.library_panel.toggleViewAction())
        view_menu.addSeparator()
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

    # --- components ------------------------------------------------------------

    def add_component(self, component_id: str, pos: QPointF) -> ComponentItem | None:
        definition = self.library.get(component_id)
        if definition is None:
            log.error(f"Unknown component '{component_id}'")
            return None
        item = ComponentItem(definition, self.scene.next_reference(definition.prefix))
        item.setPos(pos)
        self.scene.addItem(item)
        self.scene.clearSelection()
        item.setSelected(True)
        return item

    def __place_at_view_center(self, component_id: str) -> None:
        center = self.view.mapToScene(self.view.viewport().rect().center())
        self.add_component(component_id, snap(center))

    def __selected_components(self) -> list[ComponentItem]:
        return [i for i in self.scene.selectedItems() if isinstance(i, ComponentItem)]

    def __rotate_selected(self) -> None:
        for item in self.__selected_components():
            item.rotate(90)

    def __delete_selected(self) -> None:
        for item in self.__selected_components():
            self.scene.removeItem(item)

    def __reload_library(self) -> None:
        self.library.reload()
        self.library_panel.refresh()
        self.statusBar().showMessage(f"Loaded {len(self.library.components)} components", 3000)

    def __open_component_folder(self) -> None:
        cfg.USER_COMPONENT_DIR.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(cfg.USER_COMPONENT_DIR)))

    # --- view ------------------------------------------------------------------

    def __set_grid_visible(self, visible: bool) -> None:
        self.scene.show_grid = visible
        self.scene.update()

    def __on_cursor_moved(self, pos: QPointF) -> None:
        self._pos_label.setText(f"X: {pos.x():.0f}  Y: {pos.y():.0f}")

    def __on_zoom_changed(self, zoom: float) -> None:
        self._zoom_label.setText(f"{zoom * 100:.0f} %")
