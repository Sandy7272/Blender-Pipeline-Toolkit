"""Operator registration for the Photogrammetry Cleanup add-on."""

import bpy

from .clean_ops import PC_OT_clean

_CLASSES = (PC_OT_clean,)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
