"""Operator registration for the Scene Builder add-on."""

import bpy

from .build_ops import SB_OT_build, SB_OT_clear

_CLASSES = (SB_OT_build, SB_OT_clear)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
