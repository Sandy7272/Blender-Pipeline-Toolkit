"""Add-on preferences (persisted per user, not per .blend)."""

from __future__ import annotations

import bpy
from bpy.props import EnumProperty
from bpy.types import AddonPreferences

from ..utils.logging_setup import set_level

# The package name used at registration time. Set by the top-level __init__.
PACKAGE_NAME = __package__.split(".")[0] if __package__ else "asset_optimizer"


def _on_log_level_changed(self, context) -> None:
    set_level(self.log_level)


class AO_Preferences(AddonPreferences):
    bl_idname = PACKAGE_NAME

    log_level: EnumProperty(
        name="Log Level",
        description="Verbosity of console logging",
        items=[
            ("DEBUG", "Debug", "Everything, including per-object detail"),
            ("INFO", "Info", "Normal operation messages"),
            ("WARNING", "Warning", "Only warnings and errors"),
            ("ERROR", "Error", "Only errors"),
        ],
        default="INFO",
        update=_on_log_level_changed,
    )

    def draw(self, context) -> None:
        layout = self.layout
        col = layout.column()
        col.label(text="Diagnostics", icon="CONSOLE")
        col.prop(self, "log_level")
        col.separator()
        col.label(
            text="Tip: open the system console to see detailed logs.",
            icon="INFO",
        )


def get_prefs(context) -> "AO_Preferences | None":
    """Return this add-on's preferences, or ``None`` if unavailable."""
    addon = context.preferences.addons.get(PACKAGE_NAME)
    return addon.preferences if addon else None


def register() -> None:
    bpy.utils.register_class(AO_Preferences)


def unregister() -> None:
    bpy.utils.unregister_class(AO_Preferences)
