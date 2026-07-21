"""Operator registration for the Asset Optimizer add-on."""

import bpy

from .analyze import AO_OT_analyze
from .optimize import AO_OT_optimize

_CLASSES = (
    AO_OT_analyze,
    AO_OT_optimize,
)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
