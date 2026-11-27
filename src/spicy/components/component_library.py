from pathlib import Path

from spicy.components.component import Component, DefinitionError, load_definition
from spicy.log import log


BUILTIN_DIR = Path(__file__).parent / "builtin"


class ComponentLibrary:
    """All known component definitions, keyed by id.

    Directories are loaded in order, so a user file with the same id overrides a built-in one.
    """

    def __init__(self, directories: list[Path]) -> None:
        self.directories = directories
        self.components: dict[str, Component] = {}
        self.reload()

    def reload(self) -> None:
        self.components.clear()
        for directory in self.directories:
            if not directory.is_dir():
                continue
            for path in sorted(directory.rglob("*.y*ml")):
                try:
                    comp = load_definition(path)
                except (DefinitionError, OSError) as e:
                    log.error(f"Skipping component {path}: {e}")
                    continue
                if comp.id in self.components:
                    log.info(f"{path} overrides component '{comp.id}'")
                self.components[comp.id] = comp
        log.info(f"Loaded {len(self.components)} components")

    def get(self, component_id: str) -> Component | None:
        return self.components.get(component_id)

    def by_category(self) -> dict[str, list[Component]]:
        groups: dict[str, list[Component]] = {}
        for comp in sorted(self.components.values(), key=lambda c: (c.category, c.name)):
            groups.setdefault(comp.category, []).append(comp)
        return groups
