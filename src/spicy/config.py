from pathlib import Path


PROJECT_NAME = "spicy"

GRID_SIZE = 10          # canvas units between grid lines; component pins must sit on this grid

# Component definitions (*.yaml). User files override built-ins with the same id.
BUILTIN_COMPONENT_DIR = Path(__file__).parent / "components" / "builtin"
USER_COMPONENT_DIR = Path.home() / ".config" / PROJECT_NAME / "components"

COMPONENT_MIME_TYPE = "application/x-spicy-component"  # drag & drop payload: component id
