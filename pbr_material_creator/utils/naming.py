"""Texture filename analysis: detect PBR map types and group textures into sets.

Real-world texture packs (ambientCG, Poliigon, Quixel, Substance, etc.) name
their maps with a base name plus a map-type token, e.g.::

    Wood_BaseColor_2K.png   ->  base "Wood",  map BASE_COLOR
    TilesWhite_NRM_2K.jpg   ->  base "TilesWhite", map NORMAL
    RockAlbedo.png          ->  base "Rock", map BASE_COLOR   (camelCase)

The classifier tokenizes on separators *and* camelCase / letter-digit
boundaries, then matches each token against a synonym table.
"""

from __future__ import annotations

import os
import re
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

# Ordered so the label lookup is stable; keys are the canonical map types.
MAP_SYNONYMS: Dict[str, List[str]] = {
    "BASE_COLOR": ["basecolor", "albedo", "diffuse", "diff", "color", "col", "base", "alb"],
    "METALLIC": ["metallic", "metalness", "metal", "mtl", "met"],
    "ROUGHNESS": ["roughness", "rough", "rgh"],
    "GLOSSINESS": ["glossiness", "gloss", "gls"],
    "NORMAL": ["normal", "nrm", "norm", "nor", "nml"],
    "AO": ["occlusion", "ao", "occ"],
    "HEIGHT": ["height", "displacement", "disp", "dsp", "bump", "bmp"],
    "EMISSION": ["emission", "emissive", "emit", "emis", "glow"],
    "OPACITY": ["opacity", "alpha", "transparency", "mask", "opac"],
    "SPECULAR": ["specular", "spec", "reflection", "refl"],
}

MAP_LABELS: Dict[str, str] = {
    "BASE_COLOR": "Base Color",
    "METALLIC": "Metallic",
    "ROUGHNESS": "Roughness",
    "GLOSSINESS": "Glossiness",
    "NORMAL": "Normal",
    "AO": "Ambient Occlusion",
    "HEIGHT": "Height / Displacement",
    "EMISSION": "Emission",
    "OPACITY": "Opacity",
    "SPECULAR": "Specular",
}

# Tokens that are neither part of the base name nor a map type.
IGNORE_TOKENS = {
    "1k", "2k", "4k", "8k", "16k",
    "512", "1024", "2048", "4096", "8192",
    "srgb", "raw", "linear", "preview", "gl", "dx", "ambient",
    "png", "jpg", "jpeg", "tga", "tif", "tiff", "exr", "bmp", "webp",
}

IMAGE_EXTS = {
    ".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff",
    ".exr", ".bmp", ".webp", ".hdr",
}

# Build a token -> map_type reverse lookup.
_TOKEN_TO_TYPE: Dict[str, str] = {}
for _map_type, _tokens in MAP_SYNONYMS.items():
    for _tok in _tokens:
        _TOKEN_TO_TYPE.setdefault(_tok, _map_type)


def split_tokens(segment: str) -> List[str]:
    """Tokenize a single filename segment on camelCase boundaries.

    Digit boundaries are intentionally *not* split so resolution tags such as
    ``2K`` survive as one token and can be ignored wholesale.
    """
    tokens: List[str] = []
    for part in re.split(r"[ _\-.]+", segment):
        if not part:
            continue
        spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", part)  # lower -> Upper
        tokens.extend(spaced.split())
    return [t.lower() for t in tokens if t]


def _classify_segment(segment: str) -> Optional[str]:
    """Return the map type a segment denotes, preferring the most specific token."""
    best: Optional[Tuple[int, str]] = None
    for tok in split_tokens(segment):
        map_type = _TOKEN_TO_TYPE.get(tok)
        if map_type is not None and (best is None or len(tok) > best[0]):
            best = (len(tok), map_type)
    return best[1] if best else None


def _is_pure_ignore(segment: str) -> bool:
    toks = split_tokens(segment)
    return bool(toks) and all(t in IGNORE_TOKENS for t in toks)


def _is_ignore_or_map(segment: str) -> bool:
    toks = split_tokens(segment)
    return bool(toks) and all(
        t in IGNORE_TOKENS or t in _TOKEN_TO_TYPE for t in toks
    )


def _base_from_leading(segments: List[str]) -> str:
    """Join leading segments into a base name.

    Trailing map/ignore segments are dropped, but the first segment is always
    kept so material names like ``Metal`` (which collides with a synonym) survive.
    """
    segs = list(segments)
    while len(segs) > 1 and _is_ignore_or_map(segs[-1]):
        segs.pop()
    return "".join(segs)


def _base_from_single(segment: str) -> str:
    """Derive a base name from a single concatenated segment (e.g. RockAlbedo)."""
    base_toks = [
        t
        for t in split_tokens(segment)
        if t not in IGNORE_TOKENS and t not in _TOKEN_TO_TYPE
    ]
    return "".join(t.capitalize() for t in base_toks)


def classify(filename: str) -> Tuple[str, Optional[str]]:
    """Return ``(base_name, map_type)`` for a texture filename.

    Convention assumed: the map descriptor is the trailing segment (after any
    resolution/format tag), and the base name is the prefix. ``map_type`` is
    ``None`` when no map token is recognized.
    """
    stem = os.path.splitext(os.path.basename(filename))[0]
    segments = [s for s in re.split(r"[ _\-.]+", stem) if s]
    if not segments:
        return "Material", None

    # Drop trailing resolution/format tags to expose the real map segment.
    while len(segments) > 1 and _is_pure_ignore(segments[-1]):
        segments.pop()

    map_type = _classify_segment(segments[-1])
    if map_type is None:
        return (_base_from_leading(segments) or "Material"), None

    leading = segments[:-1]
    if leading:
        base_name = _base_from_leading(leading)
    else:
        base_name = _base_from_single(segments[-1])
    return (base_name or "Material"), map_type


def iter_texture_files(folder: str, recursive: bool) -> List[str]:
    """Return all image files under ``folder``."""
    results: List[str] = []
    if recursive:
        for root, _dirs, files in os.walk(folder):
            for name in files:
                if os.path.splitext(name)[1].lower() in IMAGE_EXTS:
                    results.append(os.path.join(root, name))
    else:
        for name in os.listdir(folder):
            full = os.path.join(folder, name)
            if os.path.isfile(full) and os.path.splitext(name)[1].lower() in IMAGE_EXTS:
                results.append(full)
    return sorted(results)


def scan_folder(folder: str, recursive: bool = False) -> Dict[str, Dict[str, str]]:
    """Group textures under ``folder`` into ``{base_name: {map_type: path}}``."""
    sets: Dict[str, Dict[str, str]] = defaultdict(dict)
    for path in iter_texture_files(folder, recursive):
        base_name, map_type = classify(path)
        if map_type is None:
            continue
        # Keep the first file found for a given base+type combination.
        sets[base_name].setdefault(map_type, path)
    return dict(sets)
