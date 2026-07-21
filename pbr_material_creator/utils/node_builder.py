"""Build a Principled BSDF material graph from a set of detected texture maps.

Wiring rules (physically correct):
* Base Color / Emission images are sRGB; every other map is Non-Color data.
* Normal maps route through a Normal Map node.
* Height routes to a Bump node (or the material displacement output).
* AO is multiplied into the base color.
* Glossiness (when no roughness map exists) is inverted into roughness.

Input names are resolved defensively so the code survives Blender's
Principled BSDF socket renames across 4.x / 5.x.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Optional

import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Material, Node, NodeSocket

_LOG = get_logger()

# Maps that should be interpreted as sRGB color; everything else is Non-Color.
_COLOR_MAPS = {"BASE_COLOR", "EMISSION"}


def _socket(node: "Node", *names: str) -> Optional["NodeSocket"]:
    """Return the first input socket that exists among ``names``."""
    for name in names:
        if name in node.inputs:
            return node.inputs[name]
    return None


def _typed_socket(sockets, name: str, sock_type: str) -> Optional["NodeSocket"]:
    """Return the socket matching both ``name`` and ``type``.

    Required for ``ShaderNodeMix``, whose A/B/Factor/Result sockets are
    duplicated per data type (Float/Vector/Color) under the same names.
    """
    for socket in sockets:
        if socket.name == name and socket.type == sock_type:
            return socket
    return None


def _load_image(path: str, is_color: bool) -> "bpy.types.Image":
    image = bpy.data.images.load(path, check_existing=True)
    try:
        image.colorspace_settings.name = "sRGB" if is_color else "Non-Color"
    except (TypeError, KeyError):  # pragma: no cover - unusual color configs
        _LOG.warning("Could not set color space for %s", path)
    return image


def build_material(
    name: str,
    maps: Dict[str, str],
    displacement_mode: str = "BUMP",
) -> "Material":
    """Create and return a new material wired from ``maps``.

    ``displacement_mode`` is one of ``BUMP``, ``DISPLACEMENT`` or ``NONE``.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    links = tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (400, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    tex_x = -900
    spacing = 320
    index = 0

    def place() -> tuple:
        nonlocal index
        loc = (tex_x, 300 - index * spacing)
        index += 1
        return loc

    def new_tex(map_type: str) -> "Node":
        node = nodes.new("ShaderNodeTexImage")
        node.image = _load_image(maps[map_type], map_type in _COLOR_MAPS)
        node.location = place()
        node.label = map_type
        return node

    # --- Base color (+ AO multiply) ----------------------------------------
    if "BASE_COLOR" in maps:
        base_tex = new_tex("BASE_COLOR")
        base_socket = _socket(bsdf, "Base Color")
        if "AO" in maps:
            ao_tex = new_tex("AO")
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.location = (-500, 300)
            fac = _typed_socket(mix.inputs, "Factor", "VALUE")
            in_a = _typed_socket(mix.inputs, "A", "RGBA")
            in_b = _typed_socket(mix.inputs, "B", "RGBA")
            result = _typed_socket(mix.outputs, "Result", "RGBA")
            if fac is not None:
                fac.default_value = 1.0
            if in_a is not None and in_b is not None and result is not None:
                links.new(base_tex.outputs["Color"], in_a)
                links.new(ao_tex.outputs["Color"], in_b)
                if base_socket is not None:
                    links.new(result, base_socket)
        elif base_socket is not None:
            links.new(base_tex.outputs["Color"], base_socket)

    # --- Metallic ----------------------------------------------------------
    if "METALLIC" in maps:
        tex = new_tex("METALLIC")
        socket = _socket(bsdf, "Metallic")
        if socket is not None:
            links.new(tex.outputs["Color"], socket)

    # --- Roughness / Glossiness -------------------------------------------
    rough_socket = _socket(bsdf, "Roughness")
    if "ROUGHNESS" in maps:
        tex = new_tex("ROUGHNESS")
        if rough_socket is not None:
            links.new(tex.outputs["Color"], rough_socket)
    elif "GLOSSINESS" in maps:
        tex = new_tex("GLOSSINESS")
        invert = nodes.new("ShaderNodeInvert")
        invert.location = (-500, -300)
        links.new(tex.outputs["Color"], invert.inputs["Color"])
        if rough_socket is not None:
            links.new(invert.outputs["Color"], rough_socket)

    # --- Specular ----------------------------------------------------------
    if "SPECULAR" in maps:
        tex = new_tex("SPECULAR")
        socket = _socket(bsdf, "Specular IOR Level", "Specular")
        if socket is not None:
            links.new(tex.outputs["Color"], socket)

    # --- Emission ----------------------------------------------------------
    if "EMISSION" in maps:
        tex = new_tex("EMISSION")
        socket = _socket(bsdf, "Emission Color", "Emission")
        if socket is not None:
            links.new(tex.outputs["Color"], socket)
        strength = _socket(bsdf, "Emission Strength")
        if strength is not None:
            strength.default_value = 1.0

    # --- Opacity / Alpha ---------------------------------------------------
    if "OPACITY" in maps:
        tex = new_tex("OPACITY")
        socket = _socket(bsdf, "Alpha")
        if socket is not None:
            links.new(tex.outputs["Color"], socket)
        # Enable transparency where the API supports it (varies by version).
        if hasattr(mat, "blend_method"):
            try:
                mat.blend_method = "HASHED"
            except TypeError:  # pragma: no cover - EEVEE Next removed this
                pass

    # --- Normal & Height ---------------------------------------------------
    normal_output = None
    if "NORMAL" in maps:
        tex = new_tex("NORMAL")
        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.location = (-500, -600)
        links.new(tex.outputs["Color"], normal_map.inputs["Color"])
        normal_output = normal_map.outputs["Normal"]

    if "HEIGHT" in maps and displacement_mode != "NONE":
        tex = new_tex("HEIGHT")
        if displacement_mode == "BUMP":
            bump = nodes.new("ShaderNodeBump")
            bump.location = (-250, -600)
            links.new(tex.outputs["Color"], bump.inputs["Height"])
            if normal_output is not None:
                links.new(normal_output, bump.inputs["Normal"])
            normal_output = bump.outputs["Normal"]
        else:  # DISPLACEMENT
            disp = nodes.new("ShaderNodeDisplacement")
            disp.location = (0, -600)
            links.new(tex.outputs["Color"], disp.inputs["Height"])
            links.new(disp.outputs["Displacement"], output.inputs["Displacement"])

    if normal_output is not None:
        normal_socket = _socket(bsdf, "Normal")
        if normal_socket is not None:
            links.new(normal_output, normal_socket)

    return mat
