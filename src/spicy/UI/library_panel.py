from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDockWidget

from spicy.components.component_library import ComponentLibrary
from spicy.UI.component_tree import ComponentTree


class LibraryPanel(QDockWidget):
    """Dock that lists the component library."""

    component_activated = Signal(str)  # component id

    def __init__(self, library: ComponentLibrary, parent=None) -> None:
        super().__init__("Components", parent)
        self.setObjectName("LibraryPanel")  # lets QMainWindow save and restore the dock layout
        self.__library = library

        self.__tree = ComponentTree(self)
        self.__tree.component_activated.connect(self.component_activated)
        self.setWidget(self.__tree)

        self.refresh()

    def refresh(self) -> None:
        """Shows the library's current contents, e.g. after it was reloaded."""
        self.__tree.populate(self.__library)
