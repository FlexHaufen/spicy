from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPen, QWheelEvent
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView


GRID_SIZE = 10          # scene units between minor grid lines
MAJOR_EVERY = 5         # every n-th line is a major line
SCENE_EXTENT = 10_000   # scene spans [-extent, extent] in both axes

MIN_ZOOM = 0.1
MAX_ZOOM = 20.0
ZOOM_STEP = 1.15


def snap(point: QPointF, grid: int = GRID_SIZE) -> QPointF:
    """Rounds a scene position to the nearest grid intersection."""
    return QPointF(round(point.x() / grid) * grid, round(point.y() / grid) * grid)


class CircuitScene(QGraphicsScene):
    """Holds the circuit items. Draws the grid as background so it never ends up as an item."""

    BACKGROUND = QColor("#ffffff")
    MINOR = QColor("#ececec")
    MAJOR = QColor("#d4d4d4")
    AXIS = QColor("#b0b0b0")

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setSceneRect(-SCENE_EXTENT, -SCENE_EXTENT, 2 * SCENE_EXTENT, 2 * SCENE_EXTENT)
        self.show_grid = True   # turned off while exporting

    def drawBackground(self, painter: QPainter, rect: QRectF) -> None:
        painter.fillRect(rect, self.BACKGROUND)
        if not self.show_grid:
            return

        # skip minor lines once they would be closer than ~6 px on screen
        scale = painter.worldTransform().m11()
        step = GRID_SIZE if GRID_SIZE * scale >= 6 else GRID_SIZE * MAJOR_EVERY
        if step * scale < 6:
            return

        left = int(rect.left() // step) * step
        top = int(rect.top() // step) * step
        major = GRID_SIZE * MAJOR_EVERY

        pen = QPen()
        pen.setCosmetic(True)  # 1 px wide regardless of zoom
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        x = left
        while x <= rect.right():
            pen.setColor(self.AXIS if x == 0 else self.MAJOR if x % major == 0 else self.MINOR)
            painter.setPen(pen)
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            x += step

        y = top
        while y <= rect.bottom():
            pen.setColor(self.AXIS if y == 0 else self.MAJOR if y % major == 0 else self.MINOR)
            painter.setPen(pen)
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            y += step


class CanvasView(QGraphicsView):
    """Viewport onto the scene: wheel zooms around the cursor, middle mouse pans."""

    cursor_moved = Signal(QPointF)  # snapped scene position
    zoom_changed = Signal(float)

    def __init__(self, scene: CircuitScene, parent=None) -> None:
        super().__init__(scene, parent)
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setMouseTracking(True)

        self._pan_start: QPointF | None = None
        self.centerOn(0, 0)

    @property
    def zoom(self) -> float:
        return self.transform().m11()

    def set_zoom(self, zoom: float) -> None:
        zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
        self.scale(zoom / self.zoom, zoom / self.zoom)
        self.zoom_changed.emit(self.zoom)

    def reset_view(self) -> None:
        self.set_zoom(1.0)
        self.centerOn(0, 0)

    # --- input -----------------------------------------------------------------

    def wheelEvent(self, event: QWheelEvent) -> None:
        delta = event.angleDelta().y()
        if delta == 0:
            return
        self.set_zoom(self.zoom * (ZOOM_STEP if delta > 0 else 1 / ZOOM_STEP))

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_start = event.position()
            self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._pan_start is not None:
            delta = event.position() - self._pan_start
            self._pan_start = event.position()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - int(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - int(delta.y()))
            event.accept()
        else:
            super().mouseMoveEvent(event)
        self.cursor_moved.emit(snap(self.mapToScene(event.position().toPoint())))

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.MiddleButton and self._pan_start is not None:
            self._pan_start = None
            self.viewport().unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)
