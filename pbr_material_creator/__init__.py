"""PBR Material Creator - build Principled BSDF materials from texture folders."""

from __future__ import annotations

bl_info = {
    "name": "PBR Material Creator",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > PBR",
    "description": "Auto-detect texture maps and build validated PBR materials",
    "warning": "",
    "doc_url": "",
    "category": "Material",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("PBR Material Creator %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("PBR Material Creator unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
