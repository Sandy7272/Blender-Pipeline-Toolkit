"""Validate and Auto-Fix operators."""

from __future__ import annotations

import os
import time

import bpy
from bpy.types import Operator

from ..utils import checks, fixes, report
from ..utils.logging_setup import get_logger

_LOG = get_logger()


def _scope_objects(context):
    settings = context.scene.asset_validator
    if settings.scope == "SELECTED":
        return list(context.selected_objects)
    return list(context.scene.objects)


def _store_results(settings, issues) -> None:
    counts = report.counts_by_severity(issues)
    settings.last_errors = counts[checks.ERROR]
    settings.last_warnings = counts[checks.WARNING]
    settings.last_infos = counts[checks.INFO]
    settings.has_result = True
    # Cap what we cache for the panel to keep the UI snappy.
    lines = [f"{i.severity[0]} {i.obj}: {i.message}" for i in issues[:20]]
    if len(issues) > 20:
        lines.append(f"...and {len(issues) - 20} more")
    settings.last_report = "\n".join(lines)


def _write_report(context, issues) -> None:
    settings = context.scene.asset_validator
    directory = bpy.path.abspath(settings.report_directory)
    try:
        os.makedirs(directory, exist_ok=True)
    except OSError as exc:
        _LOG.warning("Could not create report folder: %s", exc)
        return
    stamp = time.strftime("%Y%m%d_%H%M%S")
    base = os.path.join(directory, f"validation_{stamp}")
    try:
        if settings.report_format in {"CSV", "BOTH"}:
            report.write_csv(issues, base + ".csv")
        if settings.report_format in {"HTML", "BOTH"}:
            report.write_html(issues, base + ".html")
        _LOG.info("Validation report written to %s", directory)
    except OSError as exc:
        _LOG.warning("Could not write report: %s", exc)


class AV_OT_validate(Operator):
    """Validate the scope and report issues"""

    bl_idname = "asset_validator.validate"
    bl_label = "Validate"
    bl_description = "Run all enabled checks and report issues"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.asset_validator
        objects = _scope_objects(context)
        if not objects:
            self.report({"WARNING"}, "No objects in scope.")
            return {"CANCELLED"}

        issues = checks.validate_objects(objects, settings)
        _store_results(settings, issues)
        if settings.write_report:
            _write_report(context, issues)

        counts = report.counts_by_severity(issues)
        _LOG.info(
            "Validation: %d error(s), %d warning(s), %d info",
            counts[checks.ERROR], counts[checks.WARNING], counts[checks.INFO],
        )
        self.report(
            {"WARNING"} if counts[checks.ERROR] or counts[checks.WARNING] else {"INFO"},
            f"{counts[checks.ERROR]} error(s), {counts[checks.WARNING]} warning(s), "
            f"{counts[checks.INFO]} info",
        )
        return {"FINISHED"}


class AV_OT_autofix(Operator):
    """Apply safe automatic fixes, then re-validate"""

    bl_idname = "asset_validator.autofix"
    bl_label = "Auto-Fix"
    bl_description = "Apply scale, recalculate normals and remove loose geometry"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.asset_validator
        objects = _scope_objects(context)
        if not objects:
            self.report({"WARNING"}, "No objects in scope.")
            return {"CANCELLED"}

        counts = fixes.autofix(context, objects, settings)
        # Re-validate so the panel reflects the fixed state.
        issues = checks.validate_objects(_scope_objects(context), settings)
        _store_results(settings, issues)

        summary = ", ".join(f"{k}: {v}" for k, v in counts.items()) or "no changes"
        _LOG.info("Auto-fix: %s", summary)
        self.report({"INFO"}, f"Auto-fix - {summary}")
        return {"FINISHED"}
