"""Panel registration for the Batch I/O Manager add-on."""

import bpy

from .main_panel import BIO_PT_export, BIO_PT_import, BIO_PT_report

_CLASSES = (BIO_PT_import, BIO_PT_export, BIO_PT_report)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
