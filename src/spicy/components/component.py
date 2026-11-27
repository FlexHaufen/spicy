from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainterPath


@dataclass(frozen=True)
class Pin:
    """Connection point, relative to the component origin."""
    name: str
    pos: QPointF


@dataclass(frozen=True)
class Shape:
    """One drawing primitive of a component symbol."""
    path: QPainterPath
    width: float
    fill: bool


@dataclass(frozen=True)
class Component:
    """A component type, as read from a definition file. Placed instances are ComponentItems."""
    id: str
    name: str
    category: str
    prefix: str             # designator prefix, e.g. "R" -> R1, R2. Empty = no designator
    pins: tuple[Pin, ...]
    shapes: tuple[Shape, ...]
    properties: dict[str, str] = field(default_factory=dict)
    source: Path | None = None

    def outline(self) -> QPainterPath:
        """All shapes merged into one path. Used for previews and bounds."""
        path = QPainterPath()
        for shape in self.shapes:
            path.addPath(shape.path)
        return path
