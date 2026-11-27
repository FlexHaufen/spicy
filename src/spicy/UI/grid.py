from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen

from spicy.config import GRID_SIZE


class Grid:
    """Snapping to and drawing of the editor grid.

    The grid is drawn as the scene background, so it never becomes an item.
    """

    SIZE = GRID_SIZE        # canvas units between minor lines
    MAJOR_EVERY = 5         # every n-th line is a major line
    MIN_SPACING_PX = 6      # lines closer than this on screen are skipped

    MINOR_COLOR = QColor("#ececec")
    MAJOR_COLOR = QColor("#d4d4d4")
    AXIS_COLOR = QColor("#b0b0b0")

    def __init__(self) -> None:
        self.__visible = True

    @property
    def visible(self) -> bool:
        return self.__visible

    @visible.setter
    def visible(self, visible: bool) -> None:
        self.__visible = visible

    @classmethod
    def snap(cls, point: QPointF) -> QPointF:
        """Rounds a position to the nearest grid intersection."""
        return QPointF(round(point.x() / cls.SIZE) * cls.SIZE, round(point.y() / cls.SIZE) * cls.SIZE)

    def draw(self, painter: QPainter, rect: QRectF) -> None:
        """Draws the grid lines inside rect (scene coordinates)."""
        if not self.__visible:
            return

        # fall back to major lines only, then nothing, as the view zooms out
        scale = painter.worldTransform().m11()
        step = self.SIZE if self.SIZE * scale >= self.MIN_SPACING_PX else self.SIZE * self.MAJOR_EVERY
        if step * scale < self.MIN_SPACING_PX:
            return

        pen = QPen()
        pen.setCosmetic(True)  # 1 px wide regardless of zoom
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        x = int(rect.left() // step) * step
        while x <= rect.right():
            pen.setColor(self.__line_color(x))
            painter.setPen(pen)
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            x += step

        y = int(rect.top() // step) * step
        while y <= rect.bottom():
            pen.setColor(self.__line_color(y))
            painter.setPen(pen)
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            y += step

        painter.restore()

    def __line_color(self, coordinate: int) -> QColor:
        if coordinate == 0:
            return self.AXIS_COLOR
        if coordinate % (self.SIZE * self.MAJOR_EVERY) == 0:
            return self.MAJOR_COLOR
        return self.MINOR_COLOR
