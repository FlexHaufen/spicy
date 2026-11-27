from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPathStroker, QPen
from PySide6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from spicy.components.component import Component
from spicy.UI.canvas import snap


INK = QColor("#000000")
PIN_COLOR = QColor("#d03030")
SELECTION_COLOR = QColor("#2f7de1")
PIN_RADIUS = 1.5


class ComponentItem(QGraphicsItem):
    """One placed instance of a ComponentDef on the canvas."""

    def __init__(self, definition: Component, ref: str = "") -> None:
        super().__init__()
        self.definition = definition
        self.ref = ref
        self.properties = dict(definition.properties)

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            | QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

        stroker = QPainterPathStroker()
        stroker.setWidth(max((s.width for s in definition.shapes), default=1) + 2)
        bounds = stroker.createStroke(definition.outline()).boundingRect()
        for pin in definition.pins:
            bounds = bounds.united(QRectF(pin.pos.x() - PIN_RADIUS, pin.pos.y() - PIN_RADIUS, 2 * PIN_RADIUS, 2 * PIN_RADIUS))
        self._bounds = bounds.adjusted(-1, -1, 1, 1)

    # --- model -----------------------------------------------------------------

    def set_property(self, key: str, value: str) -> None:
        self.properties[key] = value

    def set_ref(self, ref: str) -> None:
        self.ref = ref

    def rotate(self, degrees: float = 90) -> None:
        self.setRotation((self.rotation() + degrees) % 360)

    def pin_positions(self) -> dict[str, QPointF]:
        """Pin name -> scene position."""
        return {pin.name: self.mapToScene(pin.pos) for pin in self.definition.pins}

    # --- QGraphicsItem ---------------------------------------------------------

    def boundingRect(self) -> QRectF:
        return self._bounds

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: QWidget | None = None) -> None:
        exporting = getattr(self.scene(), "exporting", False)

        for shape in self.definition.shapes:
            pen = QPen(INK, shape.width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(QBrush(INK) if shape.fill else Qt.BrushStyle.NoBrush)
            painter.drawPath(shape.path)

        if exporting:
            return

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(PIN_COLOR)
        for pin in self.definition.pins:
            painter.drawEllipse(pin.pos, PIN_RADIUS, PIN_RADIUS)

        if self.isSelected():
            pen = QPen(SELECTION_COLOR, 0, Qt.PenStyle.DashLine)  # 0 = cosmetic 1 px
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self._bounds)

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            return snap(value)
        return super().itemChange(change, value)
