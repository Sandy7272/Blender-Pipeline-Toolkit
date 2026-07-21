"""Panel registration for the Unreal Export Toolkit add-on."""

import bpy

from .main_panel import UE_PT_export, UE_PT_main

_CLASSES = (UE_PT_main, UE_PT_export)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
