"""Operator registration for the Unreal Export Toolkit add-on."""

import bpy

from .prep_ops import UE_OT_export, UE_OT_prepare

_CLASSES = (UE_OT_prepare, UE_OT_export)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
