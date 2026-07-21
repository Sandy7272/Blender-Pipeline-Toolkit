"""Panel registration for the Three.js Export Toolkit add-on."""

import bpy

from .main_panel import T3_PT_main

_CLASSES = (T3_PT_main,)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
