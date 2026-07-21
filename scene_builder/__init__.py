"""Scene Builder - one-click lighting, world and camera setups."""

from __future__ import annotations

bl_info = {
    "name": "Scene Builder",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Scene",
    "description": "One-click studio/product/outdoor lighting, world and camera setups",
    "warning": "",
    "doc_url": "",
    "category": "Lighting",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Scene Builder %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Scene Builder unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
