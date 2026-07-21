"""Detects sibling Pipeline Toolkit add-ons and exposes their primary actions.

The dashboard has *no hard dependency* on the other add-ons. It detects whether
each one is registered by looking up the operator's RNA type in ``bpy.types``
(Blender derives ``asset_optimizer.optimize`` -> ``ASSET_OPTIMIZER_OT_optimize``),
so buttons only appear for tools that are actually installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

import bpy


@dataclass(frozen=True)
class ToolInfo:
    key: str
    label: str
    operator: str      # bl_idname of the primary action
    type_name: str     # RNA type name used for install detection
    icon: str


TOOLS: List[ToolInfo] = [
    ToolInfo("asset_optimizer", "Asset Optimizer", "asset_optimizer.optimize",
             "ASSET_OPTIMIZER_OT_optimize", "SHADERFX"),
    ToolInfo("pbr_material_creator", "PBR Material Creator", "pbr_material_creator.create",
             "PBR_MATERIAL_CREATOR_OT_create", "MATERIAL"),
    ToolInfo("batch_io_manager", "Batch I/O Manager", "batch_io_manager.import_batch",
             "BATCH_IO_MANAGER_OT_import_batch", "IMPORT"),
    ToolInfo("asset_validator", "Asset Validator", "asset_validator.validate",
             "ASSET_VALIDATOR_OT_validate", "CHECKMARK"),
    ToolInfo("render_automation", "Render Automation", "render_automation.render",
             "RENDER_AUTOMATION_OT_render", "RENDER_STILL"),
    ToolInfo("scene_builder", "Scene Builder", "scene_builder.build",
             "SCENE_BUILDER_OT_build", "WORLD"),
    ToolInfo("unreal_export", "Unreal Export", "unreal_export.export",
             "UNREAL_EXPORT_OT_export", "EXPORT"),
    ToolInfo("threejs_export", "Three.js Export", "threejs_export.export",
             "THREEJS_EXPORT_OT_export", "WORLD_DATA"),
    ToolInfo("photogrammetry_cleanup", "Photogrammetry Cleanup", "photogrammetry_cleanup.clean",
             "PHOTOGRAMMETRY_CLEANUP_OT_clean", "MOD_REMESH"),
]


def is_installed(tool: ToolInfo) -> bool:
    """Return whether the tool's operator is currently registered."""
    return hasattr(bpy.types, tool.type_name)


def installed_count() -> int:
    return sum(1 for tool in TOOLS if is_installed(tool))


def gather_scene_stats(scene) -> dict:
    """Return lightweight scene statistics for the overview."""
    objects = list(scene.objects)
    meshes = [o for o in objects if o.type == "MESH"]
    triangles = 0
    materials = set()
    for obj in meshes:
        for polygon in obj.data.polygons:
            if polygon.loop_total >= 3:
                triangles += polygon.loop_total - 2
        for slot in obj.material_slots:
            if slot.material is not None:
                materials.add(slot.material)
    return {
        "objects": len(objects),
        "meshes": len(meshes),
        "triangles": triangles,
        "materials": len(materials),
    }
