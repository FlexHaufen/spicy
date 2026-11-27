from PySide6.QtCore import QPoint, QPointF, Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent, QMouseEvent, QPainter, QWheelEvent
from PySide6.QtWidgets import QGraphicsView

from spicy.config import COMPONENT_MIME_TYPE
from spicy.UI.circuit_scene import CircuitScene
from spicy.UI.grid import Grid


class CanvasView(QGraphicsView):
    """Viewport onto the circuit scene.

    The mouse wheel zooms around the cursor, dragging with the right button pans,
    and components dragged from the library can be dropped onto it.
    """

    MIN_ZOOM = 0.1
    MAX_ZOOM = 20.0
    ZOOM_STEP = 1.15
    PAN_BUTTON = Qt.MouseButton.RightButton

    cursor_moved = Signal(QPointF)              # snapped scene position
    zoom_changed = Signal(float)
    component_dropped = Signal(str, QPointF)    # component id, snapped scene position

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
        self.setAcceptDrops(True)

        self.__pan_start: QPointF | None = None
        self.centerOn(0, 0)

    # --- zoom ------------------------------------------------------------------

    @property
    def zoom(self) -> float:
        return self.transform().m11()

    def set_zoom(self, zoom: float) -> None:
        zoom = max(self.MIN_ZOOM, min(self.MAX_ZOOM, zoom))
        self.scale(zoom / self.zoom, zoom / self.zoom)
        self.zoom_changed.emit(self.zoom)

    def zoom_in(self) -> None:
        self.set_zoom(self.zoom * self.ZOOM_STEP)

    def zoom_out(self) -> None:
        self.set_zoom(self.zoom / self.ZOOM_STEP)

    def reset_view(self) -> None:
        self.set_zoom(1.0)
        self.centerOn(0, 0)

    def center_position(self) -> QPointF:
        """Snapped scene position at the middle of the viewport."""
        return self.__snapped_scene_position(self.viewport().rect().center())

    # --- mouse -----------------------------------------------------------------

    def wheelEvent(self, event: QWheelEvent) -> None:
        delta = event.angleDelta().y()
        if delta > 0:
            self.zoom_in()
        elif delta < 0:
            self.zoom_out()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == self.PAN_BUTTON:
            self.__pan_start = event.position()
            self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.__pan_start is not None:
            delta = event.position() - self.__pan_start
            self.__pan_start = event.position()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - int(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - int(delta.y()))
            event.accept()
        else:
            super().mouseMoveEvent(event)
        self.cursor_moved.emit(self.__snapped_scene_position(event.position().toPoint()))

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == self.PAN_BUTTON and self.__pan_start is not None:
            self.__pan_start = None
            self.viewport().unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    # --- drag & drop from the library ------------------------------------------
    # Handled here instead of in the scene, which would reject drops over empty space.

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if self.__carries_component(event):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event: QDragMoveEvent) -> None:
        if self.__carries_component(event):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        if not self.__carries_component(event):
            super().dropEvent(event)
            return
        component_id = bytes(event.mimeData().data(COMPONENT_MIME_TYPE)).decode()
        self.component_dropped.emit(component_id, self.__snapped_scene_position(event.position().toPoint()))
        event.acceptProposedAction()

    # --- helpers ---------------------------------------------------------------

    def __snapped_scene_position(self, view_pos: QPoint) -> QPointF:
        return Grid.snap(self.mapToScene(view_pos))

    @staticmethod
    def __carries_component(event: QDropEvent) -> bool:
        return event.mimeData().hasFormat(COMPONENT_MIME_TYPE)
