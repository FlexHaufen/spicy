"""Parses component definition files (YAML) into ComponentDef objects.

See builtin/resistor.yaml for a fully commented example of the format.
"""

from dataclasses import dataclass, field
from pathlib import Path

import yaml
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPainterPath

from spicy.config import GRID_SIZE


DEFAULT_WIDTH = 1.5


class DefinitionError(Exception):
    """Raised when a component file is malformed. The message names the offending part."""


@dataclass(frozen=True)
class Pin:
    name: str
    pos: QPointF


@dataclass(frozen=True)
class Shape:
    path: QPainterPath
    width: float
    fill: bool


@dataclass(frozen=True)
class Component:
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


# --- parsing helpers -------------------------------------------------------------

def _numbers(value, count: int | None, what: str) -> list[float]:
    if not isinstance(value, list) or (count is not None and len(value) != count):
        raise DefinitionError(f"{what}: expected a list of {count} numbers, got {value!r}")
    try:
        return [float(v) for v in value]
    except (TypeError, ValueError):
        raise DefinitionError(f"{what}: expected numbers, got {value!r}") from None


def _point(value, what: str) -> QPointF:
    x, y = _numbers(value, 2, what)
    return QPointF(x, y)


def _points(value, minimum: int, what: str) -> list[QPointF]:
    if not isinstance(value, list) or len(value) < minimum:
        raise DefinitionError(f"{what}: expected at least {minimum} points like [x, y]")
    return [_point(p, f"{what}[{i}]") for i, p in enumerate(value)]


def _parse_shape(raw, index: int) -> Shape:
    what = f"shapes[{index}]"
    if not isinstance(raw, dict):
        raise DefinitionError(f"{what}: expected a mapping like {{line: [[x, y], [x, y]]}}")

    geometry = [k for k in raw if k in ("line", "polygon", "rect", "circle", "arc")]
    if len(geometry) != 1:
        raise DefinitionError(f"{what}: needs exactly one of line, polygon, rect, circle, arc")
    kind = geometry[0]
    value = raw[kind]
    what = f"{what}.{kind}"

    path = QPainterPath()
    match kind:
        case "line" | "polygon":
            points = _points(value, 2 if kind == "line" else 3, what)
            path.moveTo(points[0])
            for p in points[1:]:
                path.lineTo(p)
            if kind == "polygon":
                path.closeSubpath()
        case "rect":
            x, y, w, h = _numbers(value, 4, what)
            path.addRect(QRectF(x, y, w, h))
        case "circle":
            cx, cy, r = _numbers(value, 3, what)
            path.addEllipse(QPointF(cx, cy), r, r)
        case "arc":
            cx, cy, r, start, span = _numbers(value, 5, what)
            rect = QRectF(cx - r, cy - r, 2 * r, 2 * r)
            path.arcMoveTo(rect, start)
            path.arcTo(rect, start, span)

    unknown = set(raw) - {kind, "width", "fill"}
    if unknown:
        raise DefinitionError(f"shapes[{index}]: unknown keys {sorted(unknown)}")

    return Shape(path=path, width=float(raw.get("width", DEFAULT_WIDTH)), fill=bool(raw.get("fill", False)))


def _parse_pin(raw, index: int) -> Pin:
    what = f"pins[{index}]"
    if not isinstance(raw, dict) or "at" not in raw:
        raise DefinitionError(f"{what}: expected a mapping like {{name: '1', at: [x, y]}}")
    pos = _point(raw["at"], f"{what}.at")
    if pos.x() % GRID_SIZE or pos.y() % GRID_SIZE:
        raise DefinitionError(f"{what}: position {raw['at']} is not on the {GRID_SIZE} unit grid")
    return Pin(name=str(raw.get("name", index + 1)), pos=pos)


def parse_definition(data, source: Path | None = None) -> Component:
    if not isinstance(data, dict):
        raise DefinitionError("top level must be a mapping")
    for key in ("id", "name"):
        if not data.get(key):
            raise DefinitionError(f"missing required key '{key}'")

    shapes = tuple(_parse_shape(s, i) for i, s in enumerate(data.get("shapes") or []))
    if not shapes:
        raise DefinitionError("a component needs at least one shape")

    properties = data.get("properties") or {}
    if not isinstance(properties, dict):
        raise DefinitionError("properties: expected a mapping like {value: 10k}")

    return Component(
        id=str(data["id"]),
        name=str(data["name"]),
        category=str(data.get("category", "Misc")),
        prefix=str(data.get("prefix", "")),
        pins=tuple(_parse_pin(p, i) for i, p in enumerate(data.get("pins") or [])),
        shapes=shapes,
        properties={str(k): str(v) for k, v in properties.items()},
        source=source,
    )


def load_definition(path: Path) -> Component:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise DefinitionError(f"invalid YAML: {e}") from None
    return parse_definition(data, source=path)
