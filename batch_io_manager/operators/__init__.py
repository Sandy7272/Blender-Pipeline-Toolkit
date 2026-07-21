"""Operator registration for the Batch I/O Manager add-on."""

import bpy

from .batch_ops import BIO_OT_export, BIO_OT_import

_CLASSES = (BIO_OT_import, BIO_OT_export)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
