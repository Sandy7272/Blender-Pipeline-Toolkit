"""Operator registration for the Asset Validator add-on."""

import bpy

from .validate_ops import AV_OT_autofix, AV_OT_validate

_CLASSES = (AV_OT_validate, AV_OT_autofix)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
