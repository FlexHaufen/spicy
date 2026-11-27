from pathlib import Path

import yaml
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPainterPath

from spicy.components.component import Component, Pin, Shape
from spicy.config import GRID_SIZE


class DefinitionError(Exception):
    """Raised when a component file is malformed. The message names the offending part."""


class ComponentLoader:
    """Reads component definition files (YAML) into Component objects.

    See builtin/resistor.yaml for a fully commented example of the format.
    """

    DEFAULT_LINE_WIDTH = 1.5
    GEOMETRY_KEYS = ("line", "polygon", "rect", "circle", "arc")
    STYLE_KEYS = ("width", "fill")

    @classmethod
    def load(cls, path: Path) -> Component:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except UnicodeDecodeError:
            raise DefinitionError("file is not UTF-8 text") from None
        except yaml.YAMLError as e:
            raise DefinitionError(f"invalid YAML: {e}") from None
        return cls.parse(data, source=path)

    @classmethod
    def parse(cls, data, source: Path | None = None) -> Component:
        if not isinstance(data, dict):
            raise DefinitionError("top level must be a mapping")
        for key in ("id", "name"):
            if not data.get(key):
                raise DefinitionError(f"missing required key '{key}'")

        shapes = tuple(cls.__parse_shape(raw, i) for i, raw in enumerate(cls.__list(data, "shapes")))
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
            pins=tuple(cls.__parse_pin(raw, i) for i, raw in enumerate(cls.__list(data, "pins"))),
            shapes=shapes,
            properties={str(key): str(value) for key, value in properties.items()},
            source=source,
        )

    # --- sections --------------------------------------------------------------

    @classmethod
    def __parse_shape(cls, raw, index: int) -> Shape:
        what = f"shapes[{index}]"
        if not isinstance(raw, dict):
            raise DefinitionError(f"{what}: expected a mapping like {{line: [[x, y], [x, y]]}}")

        geometry = [key for key in raw if key in cls.GEOMETRY_KEYS]
        if len(geometry) != 1:
            raise DefinitionError(f"{what}: needs exactly one of {', '.join(cls.GEOMETRY_KEYS)}")
        kind = geometry[0]

        unknown = set(raw) - {kind, *cls.STYLE_KEYS}
        if unknown:
            raise DefinitionError(f"{what}: unknown keys {sorted(unknown)}")

        return Shape(
            path=cls.__build_path(kind, raw[kind], f"{what}.{kind}"),
            width=cls.__number(raw.get("width", cls.DEFAULT_LINE_WIDTH), f"{what}.width"),
            fill=bool(raw.get("fill", False)),
        )

    @classmethod
    def __build_path(cls, kind: str, value, what: str) -> QPainterPath:
        path = QPainterPath()
        match kind:
            case "line" | "polygon":
                points = cls.__points(value, 2 if kind == "line" else 3, what)
                path.moveTo(points[0])
                for point in points[1:]:
                    path.lineTo(point)
                if kind == "polygon":
                    path.closeSubpath()
            case "rect":
                x, y, width, height = cls.__numbers(value, 4, what)
                path.addRect(QRectF(x, y, width, height))
            case "circle":
                cx, cy, radius = cls.__numbers(value, 3, what)
                path.addEllipse(QPointF(cx, cy), radius, radius)
            case "arc":
                cx, cy, radius, start, span = cls.__numbers(value, 5, what)
                rect = QRectF(cx - radius, cy - radius, 2 * radius, 2 * radius)
                path.arcMoveTo(rect, start)
                path.arcTo(rect, start, span)
        return path

    @classmethod
    def __parse_pin(cls, raw, index: int) -> Pin:
        what = f"pins[{index}]"
        if not isinstance(raw, dict) or "at" not in raw:
            raise DefinitionError(f"{what}: expected a mapping like {{name: '1', at: [x, y]}}")
        pos = cls.__point(raw["at"], f"{what}.at")
        if pos.x() % GRID_SIZE or pos.y() % GRID_SIZE:
            raise DefinitionError(f"{what}: position {raw['at']} is not on the {GRID_SIZE} unit grid")
        return Pin(name=str(raw.get("name", index + 1)), pos=pos)

    # --- values ----------------------------------------------------------------

    @staticmethod
    def __list(data: dict, key: str) -> list:
        value = data.get(key) or []
        if not isinstance(value, list):
            raise DefinitionError(f"{key}: expected a list")
        return value

    @staticmethod
    def __number(value, what: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise DefinitionError(f"{what}: expected a number, got {value!r}")
        return float(value)

    @classmethod
    def __numbers(cls, value, count: int, what: str) -> list[float]:
        if not isinstance(value, list) or len(value) != count:
            raise DefinitionError(f"{what}: expected a list of {count} numbers, got {value!r}")
        return [cls.__number(v, what) for v in value]

    @classmethod
    def __point(cls, value, what: str) -> QPointF:
        x, y = cls.__numbers(value, 2, what)
        return QPointF(x, y)

    @classmethod
    def __points(cls, value, minimum: int, what: str) -> list[QPointF]:
        if not isinstance(value, list) or len(value) < minimum:
            raise DefinitionError(f"{what}: expected at least {minimum} points like [x, y]")
        return [cls.__point(point, f"{what}[{i}]") for i, point in enumerate(value)]
