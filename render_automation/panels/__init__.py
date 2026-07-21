"""Panel registration for the Render Automation add-on."""

import bpy

from .main_panel import RA_PT_engine, RA_PT_main, RA_PT_output

_CLASSES = (RA_PT_main, RA_PT_output, RA_PT_engine)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
