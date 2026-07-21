"""Validate detected texture sets: missing maps, resolution issues, mismatches."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import bpy

from .logging_setup import get_logger
from .naming import MAP_LABELS

_LOG = get_logger()

# Maps considered essential for a usable PBR material.
RECOMMENDED_MAPS = ("BASE_COLOR", "NORMAL", "ROUGHNESS")


def _is_power_of_two(value: int) -> bool:
    return value > 0 and (value & (value - 1)) == 0


def image_size(path: str) -> Optional[Tuple[int, int]]:
    """Return ``(width, height)`` for an image on disk, or ``None`` on failure."""
    try:
        image = bpy.data.images.load(path, check_existing=True)
    except RuntimeError as exc:  # pragma: no cover - unreadable file
        _LOG.warning("Could not read image %s: %s", path, exc)
        return None
    return int(image.size[0]), int(image.size[1])


def validate_set(name: str, maps: Dict[str, str]) -> List[str]:
    """Return a list of human-readable warnings for a single texture set."""
    warnings: List[str] = []

    for required in RECOMMENDED_MAPS:
        if required not in maps:
            warnings.append(f"{name}: missing {MAP_LABELS[required]} map")

    sizes: Dict[str, Tuple[int, int]] = {}
    for map_type, path in maps.items():
        size = image_size(path)
        if size is not None:
            sizes[map_type] = size

    for map_type, (width, height) in sizes.items():
        if not (_is_power_of_two(width) and _is_power_of_two(height)):
            warnings.append(
                f"{name}: {MAP_LABELS[map_type]} is {width}x{height} "
                "(non power-of-two)"
            )

    unique_sizes = set(sizes.values())
    if len(unique_sizes) > 1:
        pretty = ", ".join(f"{w}x{h}" for w, h in sorted(unique_sizes))
        warnings.append(f"{name}: mixed resolutions ({pretty})")

    return warnings


def validate_all(sets: Dict[str, Dict[str, str]]) -> List[str]:
    """Validate every set, returning a flat list of warnings."""
    warnings: List[str] = []
    for name, maps in sets.items():
        warnings.extend(validate_set(name, maps))
    return warnings
