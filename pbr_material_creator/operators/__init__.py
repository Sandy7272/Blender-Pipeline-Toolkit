"""Operator registration for the PBR Material Creator add-on."""

import bpy

from .create import PBR_OT_create
from .validate import PBR_OT_validate

_CLASSES = (PBR_OT_validate, PBR_OT_create)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
