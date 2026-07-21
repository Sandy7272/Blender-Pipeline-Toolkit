"""Generate a self-contained Three.js viewer page and a README for the export.

The viewer loads Three.js (and Draco/OrbitControls/environment) from a CDN via an
import map, then loads the exported GLB with an auto-framed camera and orbit
controls. Meshopt/KTX2 are not produced by Blender's exporter, so the README
documents the exact ``gltf-transform`` commands to apply them as a post step.
"""

from __future__ import annotations

import os

from .logging_setup import get_logger

_LOG = get_logger()

_THREE_VERSION = "0.160.0"

_VIEWER_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  html, body {{ margin: 0; height: 100%; background: #16181d; overflow: hidden; }}
  #info {{ position: fixed; top: 12px; left: 12px; font: 13px system-ui, sans-serif;
           color: #cfd3da; background: rgba(0,0,0,.35); padding: 6px 10px;
           border-radius: 8px; }}
</style>
</head>
<body>
<div id="info">__TITLE__ &middot; drag to orbit &middot; scroll to zoom</div>
<script type="importmap">
{{
  "imports": {{
    "three": "https://unpkg.com/three@__VER__/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@__VER__/examples/jsm/"
  }}
}}
</script>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';
import {{ DRACOLoader }} from 'three/addons/loaders/DRACOLoader.js';
import {{ RoomEnvironment }} from 'three/addons/environments/RoomEnvironment.js';

const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x16181d);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.01, 1000);
camera.position.set(3, 2, 4);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

const draco = new DRACOLoader();
draco.setDecoderPath('https://www.gstatic.com/draco/versioned/decoders/1.5.6/');
const loader = new GLTFLoader();
loader.setDRACOLoader(draco);

loader.load('__GLB__', (gltf) => {{
  const model = gltf.scene;
  scene.add(model);
  // Auto-frame the camera to the model bounds.
  const box = new THREE.Box3().setFromObject(model);
  const size = box.getSize(new THREE.Vector3()).length();
  const center = box.getCenter(new THREE.Vector3());
  controls.target.copy(center);
  camera.position.copy(center).add(new THREE.Vector3(size, size * 0.6, size));
  camera.near = size / 100;
  camera.far = size * 100;
  camera.updateProjectionMatrix();
}}, undefined, (err) => {{
  document.getElementById('info').textContent = 'Failed to load __GLB__: ' + err;
}});

window.addEventListener('resize', () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

renderer.setAnimationLoop(() => {{
  controls.update();
  renderer.render(scene, camera);
}});
</script>
</body>
</html>
"""


def write_viewer(html_path: str, glb_filename: str, title: str) -> None:
    """Write an HTML viewer that loads ``glb_filename`` (a sibling file)."""
    html = (
        _VIEWER_TEMPLATE
        .replace("__TITLE__", title)
        .replace("__VER__", _THREE_VERSION)
        .replace("__GLB__", glb_filename)
    )
    with open(html_path, "w", encoding="utf-8") as handle:
        handle.write(html)
    _LOG.info("Wrote viewer %s", html_path)


def write_readme(folder: str, glb_filename: str) -> None:
    """Write a README explaining how to serve the viewer and further optimize."""
    base = os.path.splitext(glb_filename)[0]
    content = f"""# Web Viewer

Exported with the Three.js Export Toolkit.

## Run locally

A browser blocks `file://` module/asset loading, so serve the folder:

```bash
python -m http.server 8000
# then open http://localhost:8000/viewer.html
```

## Files
- `{glb_filename}` - the model (GLB, Y-up; Draco-compressed if you enabled it)
- `viewer.html` - Three.js viewer (OrbitControls + environment lighting)

## Further optimization (meshopt / KTX2)

Blender's exporter does Draco but not meshopt or KTX2 texture compression. Apply
them with [glTF-Transform](https://gltf-transform.dev) as a post step:

```bash
npm install -g @gltf-transform/cli

# Meshopt geometry compression
gltf-transform meshopt {glb_filename} {base}.meshopt.glb

# KTX2 (Basis) texture compression
gltf-transform etc1s {glb_filename} {base}.ktx2.glb
```
"""
    with open(os.path.join(folder, "README.md"), "w", encoding="utf-8") as handle:
        handle.write(content)
    _LOG.info("Wrote viewer README in %s", folder)
