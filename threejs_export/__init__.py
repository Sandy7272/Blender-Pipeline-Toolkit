"""Three.js Export Toolkit - web-optimized GLB export with an HTML viewer."""

from __future__ import annotations

bl_info = {
    "name": "Three.js Export Toolkit",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Three.js",
    "description": "Export web-optimized GLB (Draco) plus a ready-to-run Three.js viewer",
    "warning": "",
    "doc_url": "",
    "category": "Import-Export",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Three.js Export Toolkit %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Three.js Export Toolkit unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
