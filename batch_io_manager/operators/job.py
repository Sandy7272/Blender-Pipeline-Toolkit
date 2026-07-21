"""Batch import/export job pipeline (shared by the modal and background paths)."""

from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING, List, Tuple

import bpy

from ..utils import formats, transforms
from ..utils.logging_setup import get_logger
from ..utils.report import BatchReport

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()


class BatchJob:
    """Resumable batch job for importing or exporting many files."""

    def __init__(self, context: "Context", settings, mode: str) -> None:
        self._context = context
        self._settings = settings
        self._mode = mode  # "IMPORT" or "EXPORT"
        self._items: List = []
        self._index = 0
        self.report = BatchReport(mode=mode)

    # -- lifecycle -----------------------------------------------------------
    def prepare(self) -> None:
        if self._mode == "IMPORT":
            self._items = self._collect_import_files()
        else:
            self._items = self._collect_export_items()
        self._index = 0
        _LOG.info("Prepared %s job with %d item(s)", self._mode, len(self._items))

    def _collect_import_files(self) -> List[Tuple[str, str]]:
        settings = self._settings
        folder = bpy.path.abspath(settings.import_folder)
        if not os.path.isdir(folder):
            return []

        enabled = [g for g in formats.IMPORT_EXTENSIONS if getattr(settings, f"imp_{g.lower()}", False)]
        allowed = formats.allowed_extensions(enabled)

        results: List[Tuple[str, str]] = []
        walker = os.walk(folder) if settings.recursive else [(folder, [], os.listdir(folder))]
        for root, _dirs, files in walker:
            for name in files:
                ext = os.path.splitext(name)[1].lower()
                if ext in allowed:
                    results.append((os.path.join(root, name), ext))
        return sorted(results)

    def _collect_export_items(self) -> List:
        settings = self._settings
        context = self._context
        if settings.export_scope == "SELECTED":
            objects = [o for o in context.selected_objects]
        else:
            objects = [o for o in context.scene.objects]
        objects = [o for o in objects if o.type in {"MESH", "CURVE", "EMPTY", "ARMATURE"}]

        folder = bpy.path.abspath(settings.export_folder)
        ext = formats.EXPORT_EXTENSION[settings.export_format]

        if settings.export_mode == "PER_OBJECT":
            return [([obj], os.path.join(folder, f"{obj.name}{ext}")) for obj in objects]
        # COMBINED
        if not objects:
            return []
        base = settings.export_basename or (context.scene.name or "export")
        return [(objects, os.path.join(folder, f"{base}{ext}"))]

    @property
    def total(self) -> int:
        return len(self._items)

    @property
    def processed(self) -> int:
        return self._index

    @property
    def progress(self) -> float:
        return 1.0 if not self._items else self._index / len(self._items)

    # -- per item work -------------------------------------------------------
    def _process_import(self, path: str, ext: str) -> None:
        settings = self._settings
        context = self._context
        name = os.path.basename(path)
        stem = os.path.splitext(name)[0]
        start = time.perf_counter()

        before = {o.name for o in context.scene.objects}
        try:
            formats.import_file(path, ext)
        except Exception as exc:
            _LOG.warning("Import failed for %s: %s", name, exc)
            self.report.add(name, "FAIL", 0, time.perf_counter() - start)
            return

        new_objects = [o for o in context.scene.objects if o.name not in before]

        if settings.move_to_origin:
            for obj in new_objects:
                transforms.move_to_origin(obj)
        if settings.apply_transforms_on_import:
            for obj in new_objects:
                transforms.apply_transforms(context, obj, True, True, True)
        if settings.auto_collection and new_objects:
            transforms.move_to_collection(context, new_objects, stem)
        if settings.rename_to_filename:
            for i, obj in enumerate(new_objects):
                obj.name = stem if len(new_objects) == 1 else f"{stem}_{i:03d}"

        self.report.add(name, "OK", len(new_objects), time.perf_counter() - start)

    def _process_export(self, objects: List["Object"], path: str) -> None:
        context = self._context
        fmt = self._settings.export_format
        name = os.path.basename(path)
        start = time.perf_counter()

        os.makedirs(os.path.dirname(path), exist_ok=True)
        for obj in context.view_layer.objects:
            obj.select_set(False)
        selected = 0
        for obj in objects:
            try:
                obj.select_set(True)
                selected += 1
            except RuntimeError:  # object not in the active view layer
                continue
        if objects:
            context.view_layer.objects.active = objects[0]

        try:
            formats.export_file(path, fmt)
            self.report.add(name, "OK", selected, time.perf_counter() - start)
        except Exception as exc:
            _LOG.warning("Export failed for %s: %s", name, exc)
            self.report.add(name, "FAIL", selected, time.perf_counter() - start)

    def step_batch(self, time_budget: float = 0.1) -> bool:
        start = time.perf_counter()
        while self._index < len(self._items):
            item = self._items[self._index]
            self._index += 1
            if self._mode == "IMPORT":
                self._process_import(item[0], item[1])
            else:
                self._process_export(item[0], item[1])
            if time.perf_counter() - start >= time_budget:
                break
        return self._index >= len(self._items)

    def run_to_completion(self) -> None:
        while not self.step_batch(time_budget=float("inf")):
            pass

    def finalize(self) -> BatchReport:
        settings = self._settings
        if settings.write_report and self.report.rows:
            directory = bpy.path.abspath(settings.report_directory)
            try:
                os.makedirs(directory, exist_ok=True)
                stamp = time.strftime("%Y%m%d_%H%M%S")
                path = os.path.join(directory, f"batch_{self._mode.lower()}_{stamp}.csv")
                self.report.write_csv(path)
                _LOG.info("Report written to %s", path)
            except OSError as exc:
                _LOG.warning("Could not write report: %s", exc)
        return self.report
