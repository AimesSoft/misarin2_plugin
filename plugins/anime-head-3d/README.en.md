# 3D Head Drawing Reference (`anime-head-3d`)

Includes both a **Cleanroom 9-Style Blendable 3D Head (v2.0, 18 built-in style & facial feature morph targets, zero-overlap independent left/right UVs)** and the **Classic 6×7 View-Morph Anime Head (with unpacked independent left/right eye UVs)**, deeply integrated with MisaRin2's paintable 3D layer engine.

![9-style cleanroom 3D head grid](media/cleanroom_9styles.png)

![Cleanroom 3D head 4-view turnaround](media/cleanroom_3view.png)

## Highlights

- **9-Style Face Mixer**: Blend Realistic, Basic, Tough, Manga Soft/Hard, Anime Soft/Hard, Toon, and Chibi baselines freely with optional normalization (`Limit Face Mixer`).
- **7-Part Facial Sculpting & Independent Direction**: Fine-tune Head, Eyebrows, Eyes, Nose, Mouth, Ears, and Neck (with independent Left / Right / Both controls for brows, eyes, and ears), non-uniform XYZ scaling, and independent head/neck Direction.
- **Zero-Overlap Independent Left/Right UV Painting**: Left and right eyes stay 100% independent when symmetry is off; toggle **3D Symmetry** to mirror across the 3D centerline at any angle.
- **Dual-Style 2048×2048 Facial Guides & Templates**: Toggle Structure Lines and Color Planes, manage multiple transparent UV sublayers, and save reusable head templates with locked base-paint layers.
- **Dual Lights, Shadows, Quad View & One-Click LT**: 7 shading modes (including Gouraud / Phong / Realistic PBR), dual directional lights with soft PCF shadows, manga perspective, synchronized 4-pane quad view, full-body figure / GLB accessory attachment, and one-click LT vector line + halftone tone extraction.

![3D symmetry painting at 3/4 view](media/symmetry_paint.png)

![Sculpt mode with color planes and UV sublayers](media/sculpt_sublayers.png)

## Usage

1. After enabling the plugin, insert a 3D head layer from any native host entry:
   - **Layer → 3D Head Reference → New 3D Head Layer (9-Style Cleanroom Head)**
   - **Layer → 3D Head Reference → New Classic 6×7 View-Morph Head**
   - **Tools → Reference Images → Insert 3D Head to Canvas**
2. Paint directly on the head with any brush; use the top 3D HUD bar to toggle **Orbit**, **3D Gizmo**, **Quad View**, and open the 4-tab **Sculpt / Paint / Shading / Scene** workbench.
