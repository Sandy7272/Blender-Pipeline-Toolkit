"""Render Automation - batch render standard views, turntables and thumbnails."""

from __future__ import annotations

bl_info = {
    "name": "Render Automation",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Render",
    "description": "Auto-frame cameras and batch render views, turntables and thumbnails",
    "warning": "",
    "doc_url": "",
    "category": "Render",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Render Automation %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Render Automation unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
