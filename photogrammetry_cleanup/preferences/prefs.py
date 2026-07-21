"""Add-on preferences for the Photogrammetry Cleanup add-on."""

from __future__ import annotations

import bpy
from bpy.props import EnumProperty
from bpy.types import AddonPreferences

from ..utils.logging_setup import set_level

PACKAGE_NAME = __package__.split(".")[0] if __package__ else "photogrammetry_cleanup"


def _on_log_level_changed(self, context) -> None:
    set_level(self.log_level)


class PC_Preferences(AddonPreferences):
    bl_idname = PACKAGE_NAME

    log_level: EnumProperty(
        name="Log Level",
        items=[
            ("DEBUG", "Debug", "Everything"),
            ("INFO", "Info", "Normal operation messages"),
            ("WARNING", "Warning", "Only warnings and errors"),
            ("ERROR", "Error", "Only errors"),
        ],
        default="INFO",
        update=_on_log_level_changed,
    )

    def draw(self, context) -> None:
        col = self.layout.column()
        col.label(text="Diagnostics", icon="CONSOLE")
        col.prop(self, "log_level")


def register() -> None:
    bpy.utils.register_class(PC_Preferences)


def unregister() -> None:
    bpy.utils.unregister_class(PC_Preferences)
