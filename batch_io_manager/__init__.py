"""Batch I/O Manager - batch import and export of 3D assets across formats."""

from __future__ import annotations

bl_info = {
    "name": "Batch I/O Manager",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Batch I/O",
    "description": "Batch import/export FBX, OBJ, glTF, STL, PLY, USD, Alembic",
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
    _LOG.info("Batch I/O Manager %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Batch I/O Manager unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
