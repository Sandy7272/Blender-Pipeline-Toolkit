"""Panel registration for the Asset Optimizer add-on."""

import bpy

from .main_panel import (
    AO_PT_main,
    AO_PT_mesh,
    AO_PT_objects,
    AO_PT_report,
    AO_PT_transforms,
)

_CLASSES = (
    AO_PT_main,
    AO_PT_mesh,
    AO_PT_objects,
    AO_PT_transforms,
    AO_PT_report,
)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
