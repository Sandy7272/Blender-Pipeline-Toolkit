"""Photogrammetry Cleanup - de-noise, repair and decimate scan meshes."""

from __future__ import annotations

bl_info = {
    "name": "Photogrammetry Cleanup",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Scan",
    "description": "Clean scans: merge, remove floating islands, fill holes, smooth, decimate",
    "warning": "",
    "doc_url": "",
    "category": "Mesh",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Photogrammetry Cleanup %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Photogrammetry Cleanup unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
