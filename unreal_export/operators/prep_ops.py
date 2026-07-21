"""Unreal preparation and export operators."""

from __future__ import annotations

import os

import bpy
from bpy.types import Operator

from ..utils import collision, exporter, naming
from ..utils.logging_setup import get_logger

_LOG = get_logger()


def _scope_objects(context):
    settings = context.scene.unreal_export
    objects = (
        list(context.selected_objects)
        if settings.scope == "SELECTED"
        else list(context.scene.objects)
    )
    return objects


def _apply_transforms(context, obj) -> bool:
    if obj.type != "MESH" or obj.data.users > 1:
        return False
    override = {
        "active_object": obj, "object": obj,
        "selected_objects": [obj], "selected_editable_objects": [obj],
    }
    try:
        with context.temp_override(**override):
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    except RuntimeError as exc:
        _LOG.warning("Transform apply failed for %s: %s", obj.name, exc)
        return False
    return True


class UE_OT_prepare(Operator):
    """Prepare selected assets for Unreal (naming, transforms, collision)"""

    bl_idname = "unreal_export.prepare"
    bl_label = "Prepare for Unreal"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.unreal_export
        meshes = [o for o in _scope_objects(context)
                  if o.type == "MESH" and not o.name.startswith("UCX_")]
        if not meshes:
            self.report({"WARNING"}, "No mesh objects in scope.")
            return {"CANCELLED"}

        applied = collisions = 0
        if settings.apply_transforms:
            for obj in meshes:
                if _apply_transforms(context, obj):
                    applied += 1
        if settings.rename_convention:
            naming.apply_naming(meshes)
        if settings.generate_collision:
            for obj in list(meshes):
                if collision.make_ucx(obj) is not None:
                    collisions += 1

        self.report(
            {"INFO"},
            f"Prepared {len(meshes)} mesh(es): {applied} transforms, "
            f"{collisions} collision mesh(es)",
        )
        return {"FINISHED"}


class UE_OT_export(Operator):
    """Export prepared assets with Unreal-friendly settings"""

    bl_idname = "unreal_export.export"
    bl_label = "Export to Unreal"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def _select_only(self, context, objects) -> None:
        for obj in context.view_layer.objects:
            obj.select_set(False)
        for obj in objects:
            try:
                obj.select_set(True)
            except RuntimeError:
                pass
        if objects:
            context.view_layer.objects.active = objects[0]

    def execute(self, context):
        settings = context.scene.unreal_export
        folder = bpy.path.abspath(settings.export_folder)
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError as exc:
            self.report({"ERROR"}, f"Cannot create folder: {exc}")
            return {"CANCELLED"}

        fmt = settings.export_format
        ext = exporter.EXTENSION[fmt]
        all_objects = _scope_objects(context)
        meshes = [o for o in all_objects if o.type == "MESH" and not o.name.startswith("UCX_")]
        if not meshes:
            self.report({"WARNING"}, "No mesh objects to export.")
            return {"CANCELLED"}

        exported = 0
        try:
            if settings.one_file_per_object:
                for obj in meshes:
                    ucx = [o for o in all_objects if o.name.startswith(f"UCX_{obj.name}_")]
                    self._select_only(context, [obj] + ucx)
                    path = os.path.join(folder, f"{obj.name}{ext}")
                    exporter.export_selection(path, fmt)
                    if settings.write_import_json:
                        exporter.write_import_json(path, fmt, bool(ucx))
                    exported += 1
            else:
                self._select_only(context, all_objects)
                base = settings.export_basename or (context.scene.name or "unreal_export")
                path = os.path.join(folder, f"{base}{ext}")
                exporter.export_selection(path, fmt)
                has_ucx = any(o.name.startswith("UCX_") for o in all_objects)
                if settings.write_import_json:
                    exporter.write_import_json(path, fmt, has_ucx)
                exported = 1
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Unreal export failed")
            self.report({"ERROR"}, f"Export failed: {exc}")
            return {"CANCELLED"}

        self.report({"INFO"}, f"Exported {exported} file(s) to {folder}")
        return {"FINISHED"}
