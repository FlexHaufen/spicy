from pathlib import Path

from spicy.components.component import Component
from spicy.components.component_loader import ComponentLoader, DefinitionError
from spicy.log import log


class ComponentLibrary:
    """All known components, keyed by id.

    Directories are loaded in order, so a file in a later directory overrides a component with the same id.
    """

    def __init__(self, directories: list[Path]) -> None:
        self.__directories = list(directories)
        self.__components: dict[str, Component] = {}
        self.reload()

    def __len__(self) -> int:
        return len(self.__components)

    def reload(self) -> None:
        self.__components.clear()
        for directory in self.__directories:
            if directory.is_dir():
                self.__load_directory(directory)
        log.info(f"Loaded {len(self)} components")

    def get(self, component_id: str) -> Component | None:
        return self.__components.get(component_id)

    def by_category(self) -> dict[str, list[Component]]:
        groups: dict[str, list[Component]] = {}
        for component in sorted(self.__components.values(), key=lambda c: (c.category, c.name)):
            groups.setdefault(component.category, []).append(component)
        return groups

    def __load_directory(self, directory: Path) -> None:
        for path in sorted(directory.rglob("*.y*ml")):
            try:
                component = ComponentLoader.load(path)
            except (DefinitionError, OSError) as e:
                log.error(f"Skipping component {path}: {e}")
                continue
            if component.id in self.__components:
                log.info(f"{path} overrides component '{component.id}'")
            self.__components[component.id] = component
