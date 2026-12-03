<p align="center">
  <img src="./assets/banner.svg" alt="AERO-EXO MARK-V Banner" width="100%" />
</p>

<p align="center">
  <strong>Real Blender 3.4+ hard-surface mechanical wings (<code>glTF-Blender-IO</code>) + interactive Three.js PBR &amp; J.A.R.V.I.S. Hologram studio.</strong>
</p>

<p align="center">
  <a href="#blender-pipeline">Blender Pipeline</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#modes--controls">Modes &amp; Controls</a> ·
  <a href="#run-locally--github-pages">Run Locally</a>
</p>

### Blender Pipeline (`bpy` + `KhronosGroup/glTF-Blender-IO`)

The MK-V symmetrical mechanical wings and dorsal Arc-Turbine hub are built procedurally inside **real Blender 3.4+** using `bmesh`, multi-segment `BEVEL` modifiers, `auto_smooth` weighted normals, and Principled BSDF clearcoat materials — then exported to `.blend` and glTF 2.0 binary (`.glb`) via Blender's native `glTF-Blender-IO`:

```bash
blender --background --python scripts/build_stark_wings_blender.py
```

This outputs:
- `models/aero_wings_mk5.blend` — native editable Blender scene with modifiers and Cycles lighting.
- `models/aero_wings_mk5.glb` — production glTF 2.0 binary ready for Three.js `GLTFLoader` or Godot.

### Architecture

<p align="center">
  <img src="./assets/schematic.svg" alt="Architecture Pipeline" width="100%" />
</p>

### Modes & Controls

| Input | Action | Behavior |
| :--- | :--- | :--- |
| <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd> | Switch Render Mode | `Blender PBR` / `J.A.R.V.I.S. Gold` / `J.A.R.V.I.S. Cyan` / `Blender Clay` |
| **Left / Right Drag / Wheel** | Orbit / Pan / Zoom | Damped 3D camera inspection around the full wings or Arc-Turbine core |
| **Explode Slider** | Radial Disassembly | Separates louvers, hull bays, dorsal armor, and thrusters radially |

### Run Locally & GitHub Pages

```bash
git clone https://github.com/dancho133/aero-exo-stark-3d.git
cd aero-exo-stark-3d
python -m http.server 8000
```

Open `http://localhost:8000` in your browser, or enable **Settings → Pages → Deploy from a branch (`main` / `root`)**.

---

MIT License © 2026 [dancho133](https://github.com/dancho133)
