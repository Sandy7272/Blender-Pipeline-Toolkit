"""Panel registration for the Pipeline Dashboard add-on."""

import bpy

from .main_panel import PD_PT_overview, PD_PT_tools

_CLASSES = (PD_PT_overview, PD_PT_tools)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
