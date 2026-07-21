"""Panel registration for the Scene Builder add-on."""

import bpy

from .main_panel import SB_PT_main, SB_PT_options

_CLASSES = (SB_PT_main, SB_PT_options)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
