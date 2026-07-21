"""Asset Optimizer - a production-ready mesh & scene optimization add-on.

Registration order matters: preferences and properties must exist before the
operators and panels that reference them.
"""

from __future__ import annotations

bl_info = {
    "name": "Asset Optimizer",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Optimize",
    "description": "Clean, optimize and score meshes and scenes for real-time engines",
    "warning": "",
    "doc_url": "",
    "category": "Object",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

# Order is significant. Reverse order is used on unregister.
_MODULES = (
    preferences,
    properties,
    operators,
    panels,
)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Asset Optimizer %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Asset Optimizer unregistered")


if __name__ == "__main__":  # pragma: no cover - convenience for text editor
    register()
