from PySide6.QtCore import QMimeData, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QDockWidget, QTreeWidget, QTreeWidgetItem

from spicy.components.component import Component
from spicy.components.component_library import ComponentLibrary
from spicy.UI.canvas import COMPONENT_MIME


ICON_SIZE = 40
ID_ROLE = Qt.ItemDataRole.UserRole


def component_icon(definition: Component, size: int = ICON_SIZE) -> QIcon:
    """Renders the component's shapes scaled to fit a square pixmap."""
    ratio = 2  # render at 2x so it stays crisp on HiDPI screens
    pixmap = QPixmap(size * ratio, size * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)

    outline = definition.outline().boundingRect()
    pad = 4
    scale = min((size - 2 * pad) / max(outline.width(), 1), (size - 2 * pad) / max(outline.height(), 1), 1.0)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(size / 2, size / 2)
    painter.scale(scale, scale)
    painter.translate(-outline.center())
    for shape in definition.shapes:
        pen = QPen(QColor("#202020"), 1.5)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QColor("#202020") if shape.fill else Qt.BrushStyle.NoBrush)
        painter.drawPath(shape.path)
    painter.end()
    return QIcon(pixmap)


class _ComponentTree(QTreeWidget):

    def mimeData(self, items: list[QTreeWidgetItem]) -> QMimeData:
        mime = QMimeData()
        component_id = items[0].data(0, ID_ROLE) if items else None
        if component_id:
            mime.setData(COMPONENT_MIME, component_id.encode())
        return mime


class LibraryPanel(QDockWidget):
    """Lists the library grouped by category. Drag an entry onto the canvas, or double-click it."""

    component_activated = Signal(str)  # component id

    def __init__(self, library: ComponentLibrary, parent=None) -> None:
        super().__init__("Components", parent)
        self.setObjectName("LibraryPanel")
        self.library = library

        self.tree = _ComponentTree(self)
        self.tree.setHeaderHidden(True)
        self.tree.setIconSize(QSize(ICON_SIZE, ICON_SIZE))
        self.tree.setDragEnabled(True)
        self.tree.setDragDropMode(QTreeWidget.DragDropMode.DragOnly)
        self.tree.itemDoubleClicked.connect(self._on_double_click)
        self.setWidget(self.tree)

        self.refresh()

    def refresh(self) -> None:
        self.tree.clear()
        for category, components in self.library.by_category().items():
            group = QTreeWidgetItem(self.tree, [category])
            group.setFlags(Qt.ItemFlag.ItemIsEnabled)
            for comp in components:
                item = QTreeWidgetItem(group, [comp.name])
                item.setIcon(0, component_icon(comp))
                item.setData(0, ID_ROLE, comp.id)
                item.setToolTip(0, str(comp.source) if comp.source else comp.id)
                item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled)
        self.tree.expandAll()

    def _on_double_click(self, item: QTreeWidgetItem) -> None:
        component_id = item.data(0, ID_ROLE)
        if component_id:
            self.component_activated.emit(component_id)
