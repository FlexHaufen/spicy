from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QGraphicsScene

from spicy.components.component import Component
from spicy.UI.component_item import ComponentItem
from spicy.UI.grid import Grid


class CircuitScene(QGraphicsScene):
    """Holds the placed components and draws the grid behind them."""

    EXTENT = 10_000         # scene spans [-EXTENT, EXTENT] in both axes
    BACKGROUND_COLOR = QColor("#ffffff")

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setSceneRect(-self.EXTENT, -self.EXTENT, 2 * self.EXTENT, 2 * self.EXTENT)
        self.__grid = Grid()
        self.__exporting = False

    @property
    def grid_visible(self) -> bool:
        return self.__grid.visible

    @grid_visible.setter
    def grid_visible(self, visible: bool) -> None:
        self.__grid.visible = visible
        self.update()

    @property
    def exporting(self) -> bool:
        """While set, only the circuit is drawn: no grid, pin markers or selection."""
        return self.__exporting

    @exporting.setter
    def exporting(self, exporting: bool) -> None:
        self.__exporting = exporting
        self.update()

    # --- components ------------------------------------------------------------

    def components(self) -> list[ComponentItem]:
        return [item for item in self.items() if isinstance(item, ComponentItem)]

    def selected_components(self) -> list[ComponentItem]:
        return [item for item in self.selectedItems() if isinstance(item, ComponentItem)]

    def add_component(self, component: Component, pos: QPointF) -> ComponentItem:
        """Places a new instance at pos, gives it the next free designator and selects it."""
        item = ComponentItem(component, self.__next_reference(component.prefix))
        item.setPos(pos)
        self.addItem(item)
        self.clearSelection()
        item.setSelected(True)
        return item

    def rotate_selected(self) -> None:
        """Rotates every selected component 90° clockwise."""
        for item in self.selected_components():
            item.rotate(90)

    def delete_selected(self) -> None:
        for item in self.selected_components():
            self.removeItem(item)

    def __next_reference(self, prefix: str) -> str:
        """Lowest free designator for a prefix, e.g. 'R3'. Empty prefix -> no designator."""
        if not prefix:
            return ""
        used = set()
        for item in self.components():
            number = item.ref.removeprefix(prefix)
            if item.ref.startswith(prefix) and number.isdigit():
                used.add(int(number))
        number = 1
        while number in used:
            number += 1
        return f"{prefix}{number}"

    # --- QGraphicsScene --------------------------------------------------------

    def drawBackground(self, painter: QPainter, rect: QRectF) -> None:
        painter.fillRect(rect, self.BACKGROUND_COLOR)
        if not self.__exporting:
            self.__grid.draw(painter, rect)
