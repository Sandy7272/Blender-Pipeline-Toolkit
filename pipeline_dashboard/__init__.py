"""Pipeline Dashboard - one hub that detects and launches the toolkit add-ons."""

from __future__ import annotations

bl_info = {
    "name": "Pipeline Dashboard",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Pipeline",
    "description": "Scene overview and one-click launcher for the Blender Pipeline Toolkit",
    "warning": "",
    "doc_url": "",
    "category": "3D View",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Pipeline Dashboard %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Pipeline Dashboard unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
