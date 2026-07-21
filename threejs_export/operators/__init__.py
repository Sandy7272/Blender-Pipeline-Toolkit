"""Operator registration for the Three.js Export Toolkit add-on."""

import bpy

from .export_ops import T3_OT_export

_CLASSES = (T3_OT_export,)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
