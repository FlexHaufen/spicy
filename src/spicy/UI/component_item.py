from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPathStroker, QPen
from PySide6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from spicy.components.component import Component
from spicy.UI.component_renderer import ComponentRenderer
from spicy.UI.grid import Grid


class ComponentItem(QGraphicsItem):
    """One placed instance of a Component on the canvas."""

    PIN_COLOR = QColor("#d03030")
    PIN_RADIUS = 1.5
    SELECTION_COLOR = QColor("#2f7de1")

    def __init__(self, component: Component, ref: str = "") -> None:
        super().__init__()
        self.__component = component
        self.__ref = ref
        self.__properties = dict(component.properties)
        self.__bounds = self.__compute_bounds()

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

    @property
    def component(self) -> Component:
        return self.__component

    @property
    def ref(self) -> str:
        """Designator such as 'R1'. Empty for symbols without a prefix."""
        return self.__ref

    @property
    def properties(self) -> dict[str, str]:
        return dict(self.__properties)

    def rotate(self, degrees: float = 90) -> None:
        self.setRotation((self.rotation() + degrees) % 360)

    def pin_positions(self) -> dict[str, QPointF]:
        """Pin name -> scene position."""
        return {pin.name: self.mapToScene(pin.pos) for pin in self.__component.pins}

    # --- QGraphicsItem ---------------------------------------------------------

    def boundingRect(self) -> QRectF:
        return self.__bounds

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget | None = None) -> None:
        ComponentRenderer.draw(painter, self.__component)
        if self.scene().exporting:
            return
        self.__draw_pins(painter)
        if self.isSelected():
            self.__draw_selection(painter)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            return Grid.snap(value)
        return super().itemChange(change, value)

    # --- helpers ---------------------------------------------------------------

    def __compute_bounds(self) -> QRectF:
        """Shapes including their line width, plus the pin markers."""
        stroker = QPainterPathStroker()
        stroker.setWidth(max(shape.width for shape in self.__component.shapes) + 2)
        bounds = stroker.createStroke(self.__component.outline()).boundingRect()
        for pin in self.__component.pins:
            radius = self.PIN_RADIUS
            bounds = bounds.united(QRectF(pin.pos.x() - radius, pin.pos.y() - radius, 2 * radius, 2 * radius))
        return bounds.adjusted(-1, -1, 1, 1)

    def __draw_pins(self, painter: QPainter) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.PIN_COLOR)
        for pin in self.__component.pins:
            painter.drawEllipse(pin.pos, self.PIN_RADIUS, self.PIN_RADIUS)

    def __draw_selection(self, painter: QPainter) -> None:
        painter.setPen(QPen(self.SELECTION_COLOR, 0, Qt.PenStyle.DashLine))  # width 0 = cosmetic 1 px
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(self.__bounds)
