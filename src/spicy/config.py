from pathlib import Path


PROJECT_NAME = "spicy"

GRID_SIZE = 10          # canvas units between grid lines; component pins must sit on this grid

# User component definitions (*.yaml). Files here override built-ins with the same id.
USER_COMPONENT_DIR = Path.home() / ".config" / PROJECT_NAME / "components"
