"""Unreal Engine naming conventions.

Applies standard asset prefixes (SM_ for static meshes, SK_ for skeletal meshes,
etc.) idempotently - re-running does not stack prefixes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Iterable, List, Tuple

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Object

# All known prefixes, so we can detect an already-prefixed name.
_ALL_PREFIXES = ("SM_", "SK_", "UCX_", "CAM_", "LGT_", "A_")


def _has_armature(obj: "Object") -> bool:
    return any(mod.type == "ARMATURE" for mod in obj.modifiers)


def prefix_for(obj: "Object") -> str:
    """Return the Unreal prefix appropriate for ``obj``."""
    if obj.type == "MESH":
        return "SK_" if _has_armature(obj) else "SM_"
    if obj.type == "ARMATURE":
        return "SK_"
    if obj.type == "CAMERA":
        return "CAM_"
    if obj.type == "LIGHT":
        return "LGT_"
    return ""


def unreal_name(obj: "Object") -> str:
    """Return the Unreal-convention name for ``obj`` (idempotent)."""
    prefix = prefix_for(obj)
    name = obj.name
    if not prefix:
        return name
    if any(name.startswith(p) for p in _ALL_PREFIXES):
        return name
    return f"{prefix}{name}"


def apply_naming(objects: Iterable["Object"]) -> List[Tuple[str, str]]:
    """Rename objects to Unreal conventions. Returns ``(old, new)`` pairs."""
    renamed: List[Tuple[str, str]] = []
    for obj in objects:
        new_name = unreal_name(obj)
        if new_name != obj.name:
            old = obj.name
            obj.name = new_name
            renamed.append((old, new_name))
    return renamed
