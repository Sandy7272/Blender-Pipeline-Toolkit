"""Package the PBR Material Creator add-on into an installable zip.

Run outside Blender with plain Python 3, or with Blender's bundled Python::

    python pbr_material_creator/build.py
"""

from __future__ import annotations

import os
import re
import zipfile

_ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_ADDON_DIR)
_PKG_NAME = os.path.basename(_ADDON_DIR)

_EXCLUDE_DIRS = {"__pycache__", ".git", "dist"}
_EXCLUDE_EXT = {".pyc", ".pyo"}


def _read_version() -> str:
    with open(os.path.join(_ADDON_DIR, "__init__.py"), "r", encoding="utf-8") as handle:
        match = re.search(r'"version":\s*\((\d+),\s*(\d+),\s*(\d+)\)', handle.read())
    return ".".join(match.groups()) if match else "0.0.0"


def build() -> str:
    version = _read_version()
    dist_dir = os.path.join(_REPO_ROOT, "dist")
    os.makedirs(dist_dir, exist_ok=True)
    zip_path = os.path.join(dist_dir, f"{_PKG_NAME}-{version}.zip")

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for root, dirs, files in os.walk(_ADDON_DIR):
            dirs[:] = [d for d in dirs if d not in _EXCLUDE_DIRS]
            for filename in files:
                if os.path.splitext(filename)[1] in _EXCLUDE_EXT:
                    continue
                abs_path = os.path.join(root, filename)
                arcname = os.path.join(_PKG_NAME, os.path.relpath(abs_path, _ADDON_DIR))
                archive.write(abs_path, arcname)

    print(f"Built {zip_path}")
    return zip_path


if __name__ == "__main__":
    build()
