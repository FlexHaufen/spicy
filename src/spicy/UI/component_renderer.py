from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QPainter, QPen, QPixmap

from spicy.components.component import Component


class ComponentRenderer:
    """Draws a component's shapes. Shared by the canvas items and the library icons."""

    INK = QColor("#000000")
    ICON_LINE_WIDTH_PX = 1.5
    ICON_PADDING = 4
    ICON_PIXEL_RATIO = 2    # render icons at 2x so they stay crisp on HiDPI screens

    @classmethod
    def draw(cls, painter: QPainter, component: Component, cosmetic_width: float | None = None) -> None:
        """Draws all shapes in component coordinates.

        Each shape uses its own line width, unless cosmetic_width is given: then every line is
        that many pixels wide regardless of scale, which keeps small previews legible.
        """
        for shape in component.shapes:
            pen = QPen(cls.INK, shape.width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if cosmetic_width is not None:
                pen.setWidthF(cosmetic_width)
                pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QBrush(cls.INK) if shape.fill else Qt.BrushStyle.NoBrush)
            painter.drawPath(shape.path)

    @classmethod
    def icon(cls, component: Component, size: int) -> QIcon:
        """Renders the component centered and scaled to fit a size x size icon."""
        pixmap = QPixmap(size * cls.ICON_PIXEL_RATIO, size * cls.ICON_PIXEL_RATIO)
        pixmap.setDevicePixelRatio(cls.ICON_PIXEL_RATIO)
        pixmap.fill(Qt.GlobalColor.transparent)

        outline = component.outline().boundingRect()
        available = size - 2 * cls.ICON_PADDING
        scale = min(available / max(outline.width(), 1), available / max(outline.height(), 1), 1.0)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(size / 2, size / 2)
        painter.scale(scale, scale)
        painter.translate(-outline.center())
        cls.draw(painter, component, cosmetic_width=cls.ICON_LINE_WIDTH_PX)
        painter.end()
        return QIcon(pixmap)
