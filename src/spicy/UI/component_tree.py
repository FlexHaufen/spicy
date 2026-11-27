from PySide6.QtCore import QMimeData, QSize, Qt, Signal
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem

from spicy.components.component import Component
from spicy.components.component_library import ComponentLibrary
from spicy.config import COMPONENT_MIME_TYPE
from spicy.UI.component_renderer import ComponentRenderer


class ComponentTree(QTreeWidget):
    """Library entries grouped by category. Entries can be dragged onto the canvas or double-clicked."""

    ICON_SIZE = 40
    ID_ROLE = Qt.ItemDataRole.UserRole

    component_activated = Signal(str)  # component id

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setIconSize(QSize(self.ICON_SIZE, self.ICON_SIZE))
        self.setDragEnabled(True)
        self.setDragDropMode(QTreeWidget.DragDropMode.DragOnly)
        self.itemDoubleClicked.connect(self.__on_item_double_clicked)

    def populate(self, library: ComponentLibrary) -> None:
        self.clear()
        for category, components in library.by_category().items():
            group = QTreeWidgetItem(self, [category])
            group.setFlags(Qt.ItemFlag.ItemIsEnabled)
            for component in components:
                self.__add_entry(group, component)
        self.expandAll()

    def mimeData(self, items: list[QTreeWidgetItem]) -> QMimeData:
        mime = QMimeData()
        component_id = items[0].data(0, self.ID_ROLE) if items else None
        if component_id:
            mime.setData(COMPONENT_MIME_TYPE, component_id.encode())
        return mime

    def __add_entry(self, group: QTreeWidgetItem, component: Component) -> None:
        entry = QTreeWidgetItem(group, [component.name])
        entry.setIcon(0, ComponentRenderer.icon(component, self.ICON_SIZE))
        entry.setData(0, self.ID_ROLE, component.id)
        entry.setToolTip(0, str(component.source) if component.source else component.id)
        entry.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled)

    def __on_item_double_clicked(self, item: QTreeWidgetItem, column: int) -> None:
        component_id = item.data(0, self.ID_ROLE)
        if component_id:
            self.component_activated.emit(component_id)
