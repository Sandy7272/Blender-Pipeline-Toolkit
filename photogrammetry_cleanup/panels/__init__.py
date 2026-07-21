"""Panel registration for the Photogrammetry Cleanup add-on."""

import bpy

from .main_panel import PC_PT_main, PC_PT_steps

_CLASSES = (PC_PT_main, PC_PT_steps)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
