"""Asset Validator - validate meshes/objects and auto-fix a safe subset."""

from __future__ import annotations

bl_info = {
    "name": "Asset Validator",
    "author": "Sandesh Gadakh",
    "version": (1, 0, 0),
    "blender": (4, 4, 0),
    "location": "View3D > Sidebar (N) > Validate",
    "description": "Validate meshes/objects (UVs, scale, normals, naming...) with reports",
    "warning": "",
    "doc_url": "",
    "category": "Object",
}

from . import operators, panels, preferences, properties
from .utils.logging_setup import get_logger

_LOG = get_logger()

_MODULES = (preferences, properties, operators, panels)


def register() -> None:
    for module in _MODULES:
        module.register()
    _LOG.info("Asset Validator %s registered", ".".join(map(str, bl_info["version"])))


def unregister() -> None:
    for module in reversed(_MODULES):
        module.unregister()
    _LOG.info("Asset Validator unregistered")


if __name__ == "__main__":  # pragma: no cover
    register()
