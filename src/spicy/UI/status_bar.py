from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QLabel, QStatusBar


class StatusBar(QStatusBar):
    """Shows the snapped cursor position and the zoom level on the right."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.__position_label = QLabel(self)
        self.__zoom_label = QLabel(self)
        self.addPermanentWidget(self.__position_label)
        self.addPermanentWidget(self.__zoom_label)
        self.show_cursor_position(QPointF(0, 0))
        self.show_zoom(1.0)

    def show_cursor_position(self, pos: QPointF) -> None:
        self.__position_label.setText(f"X: {pos.x():.0f}  Y: {pos.y():.0f}")

    def show_zoom(self, zoom: float) -> None:
        self.__zoom_label.setText(f"{zoom * 100:.0f} %")
