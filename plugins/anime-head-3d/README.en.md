# Anime 3D Head Drawing Reference (`anime-head-3d`)

An anime 3D head asset plugin preserving full lossless 6×7 view-dependent morphs (45 `vd_*` blendshapes), seamlessly integrated with MisaRin2's generic paintable 3D layer engine. Paint directly on the 3D head surface using any brush and rotate freely to inspect perspective and lighting.

![3D head paintable layer and floating HUD](media/default_head.png)

## Highlights

- **All-Brush Direct 3D Painting**: Built on a screen-space proxy buffer and UV projective baking pipeline—works with Pen, Eraser, Spray, Smudge, Liquify, Bucket, Shape, Curve Pen, Vector Pen, and custom brushes, with full Undo/Redo and `.rin` persistence.
- **3D Model-Space X Symmetry**: Symmetrically sketch eyes, brows, and facial features across the 3D centerline even from oblique 3/4, low, or high angles.
- **Dual-Style 2048×2048 Facial Guides**: Includes both **Structure Proportion Lines** and **Color Planes**, supporting solo/combined display, opacity control, and above/below paint ordering.
- **Multi-Sublayer UV Painting**: Manage multiple transparent UV paint sublayers (sketch, lineart, makeup/blush) with visibility, opacity, clear, and transparent PNG import/export.
- **Camera, Shading & Perspective Ruler Sync**: Switch between Cel, Sketch, and Sculpt shading, use built-in camera angle presets, and sync the 3D camera into MisaRin2's 1/2/3-point perspective ruler in one click.

![3D symmetry painting at 3/4 view](media/symmetry_paint.png)

![Sculpt mode with color planes and UV sublayers](media/sculpt_sublayers.png)

## Usage

1. After enabling the plugin, insert a 3D head layer from any native host entry:
   - **Layer → New 3D Head Layer**
   - **Tools → Reference Images → Insert 3D Head to Canvas**
   - **Reference Images Panel → 3D Reference → Insert 3D Head to Canvas**
2. Paint directly on the head with any brush; toggle **Orbit** in the floating HUD (or press `V` for Layer Adjust) to orbit (`Drag`), pan (`Shift + Drag`), and zoom (`Alt + Drag`).
