"""Panel registration for the Asset Validator add-on."""

import bpy

from .main_panel import AV_PT_autofix, AV_PT_checks, AV_PT_main, AV_PT_report

_CLASSES = (AV_PT_main, AV_PT_checks, AV_PT_autofix, AV_PT_report)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
