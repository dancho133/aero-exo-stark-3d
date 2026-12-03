<p align="center">
  <img src="./assets/banner.svg" alt="AERO-EXO MARK-IV Banner" width="100%" />
</p>

<p align="center">
  <strong>Procedural 3D Stark-style flight exoskeleton &amp; symmetrical mechanical wings built in pure Three.js (r128) — zero external 3D assets.</strong>
</p>

<p align="center">
  <a href="#architecture">Architecture</a> ·
  <a href="#modes--controls">Modes &amp; Controls</a> ·
  <a href="#run-locally--github-pages">Run Locally</a> ·
  <a href="#blender-import-pipeline">Blender Pipeline</a>
</p>

### What's Inside

Started from a hand-drawn half-wing sketch on graph paper and evolved into a procedural 3D hard-surface studio:

- **Sculpted anatomical armor** built with `LatheGeometry`, `SplineCurve` profiles, and non-linear vertex deformations: curved Mark-style helmet with champagne-gold faceplate and glowing eyes, muscular crimson pectorals with a smoothstep circular recess for the 4-layer Arc Reactor, domed deltoids, gauntlets with palm repulsors, quadriceps thighs, tibial-crest greaves, and aerodynamic flight boots.
- **Symmetrical mechanical wings** anchored to a contoured dorsal flight pack with twin thrusters, 13 articulated crimson-and-gold louvers per wing, curve-locked armor bays, and telescoping chrome hydraulic actuators.
- **4 instant render modes** with zero-leak material swapping: `Stark Crimson` (clearcoat 1.0 automotive paint + brushed titanium-gold + virtual car-studio `PMREMGenerator` HDRI), `J.A.R.V.I.S. Hologram` (custom GLSL Fresnel + scanline diagnostic sweep), `Mark-II Titanium`, and `ESKD Blueprint` (cross-hatching ink shader).

### Architecture

<p align="center">
  <img src="./assets/schematic.svg" alt="AERO-EXO MARK-IV Architecture Pipeline" width="100%" />
</p>

### Modes & Controls

| Input | Action | Behavior |
| :--- | :--- | :--- |
| <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd> | Switch Render Style | `Stark Crimson` / `J.A.R.V.I.S. Holo` / `Mark-II Titanium` / `ESKD Blueprint` |
| <kbd>Q</kbd> <kbd>W</kbd> <kbd>E</kbd> | Switch Pose | Smooth `Quaternion.slerp` between `Hero Stance`, `Flight`, and `Folded` |
| <kbd>R</kbd> | Reset View & Rig | Resets camera orbit, wing spread, louver pitch, and explode offset |
| **Left / Right Drag / Wheel** | Orbit / Pan / Zoom | Damped 3D camera inspection around the full suit or bust close-up |
| **Explode Slider** | Radial Disassembly | Separates faceplate, pectoral armor, Arc Reactor, pauldrons, and louvers |

### Run Locally & GitHub Pages

```bash
git clone https://github.com/dancho133/aero-exo-stark-3d.git
cd aero-exo-stark-3d
python -m http.server 8000
```

Open `http://localhost:8000` in your browser. To publish live on **GitHub Pages**, open **Settings → Pages → Deploy from a branch**, select `main` and `/ (root)`.

### Blender Import Pipeline

Click **Экспорт 3D .OBJ (для Blender)** in the inspector to download `aero_exo_stark_mk4.obj` with named sub-assemblies (`Helmet_Gold_Faceplate`, `Chest_Pectoral_Armor`, `Wing_Louver_L_1`, etc.).

1. In Blender: `File → Import → Wavefront (.obj)`.
2. Press <kbd>N</kbd> in the import dialog and verify axes: **`-Z Forward`**, **`Y Up`** (Three.js uses `Y-up` vs Blender's `Z-up`).
3. Note: the exported `.obj` contains pure geometry without `.mtl` — assign PBR shaders (`Clearcoat = 1.0`, `Metallic = 0.85+`) and add a `Bevel` + `Weighted Normal` modifier pass for close-up Cycles renders.

---

MIT License © 2026 [dancho133](https://github.com/dancho133)
