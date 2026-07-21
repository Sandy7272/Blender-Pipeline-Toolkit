"""Operator registration for the Render Automation add-on."""

import bpy

from .render_ops import RA_OT_render

_CLASSES = (RA_OT_render,)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
