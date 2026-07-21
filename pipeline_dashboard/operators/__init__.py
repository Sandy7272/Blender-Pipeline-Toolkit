"""Operator registration for the Pipeline Dashboard add-on."""

import bpy

from .dashboard_ops import PD_OT_open_docs, PD_OT_refresh_stats

_CLASSES = (PD_OT_refresh_stats, PD_OT_open_docs)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
