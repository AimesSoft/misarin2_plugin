# Minecraft 3D Reference Model (`minecraft-bedrock-3d`)

A real-time 3D reference plugin purpose-built for Minecraft skin painting and Bedrock Edition model texturing. Live-maps your active painting canvas onto character skins and block/model geometry with a draggable floating 3D viewport, 6-view orthographic comparison, 42 pose animations, and key-art-grade path-traced lighting bake.

![Real-time Minecraft 3D character skin preview and pose animation demo](media/demo.gif)

## Key Features

- **Live Canvas Texture Sync**: Every brushstroke painted on your MisaRin2 canvas immediately updates on the floating 3D model surface—no export/import round-trips required.
- **Built-In Standard Models & Custom Import**: Includes **Steve**, **Alex**, and **Block** models out of the box, plus custom Bedrock `.json` geometry import.
- **Six-View Mode & 42 Built-In Animations**: Toggle between single-view and 6-view layout in one click, and inspect joint stretching or UV seams across 42 poses and animations (waving, heroic stance, walking, saluting, running, and more).
- **Promo-Grade Lighting Bake**: Features a built-in offline path-tracing baker with sunrise water reflections, atmospheric sky, volumetric clouds, time-of-day control, and depth of field—insert straight onto your canvas or export as a high-res PNG.

## Lighting Bake & Multi-View Showcase

![Promo-grade path-traced lighting bake with sunrise reflections and volumetric clouds](media/bake.png)

![Real-time 3D skin preview for Steve and Alex character models](media/views.png)

## How to Use

1. Open or create a 64×64 Minecraft skin canvas.
2. In the menu bar, go to **Reference → Minecraft 3D Reference Model** and choose **Steve Model**, **Alex Model**, **Block Model**, or **Import Model…**.
3. Drag on the floating 3D card to orbit, switch pose animations, or click the Lighting Bake button to render a promotional image.
