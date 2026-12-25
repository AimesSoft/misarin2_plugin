# HandRef 3D Hand & Garment Reference (`handref-3d`)

A 3D hand posing and garment drapery reference studio for illustrators, adapted from the open-source [HandRef](https://handref.top/) project and deeply integrated into MisaRin2's native 3D viewport. Pose hands, study how fabric folds settle around moving joints, orbit a live floating card over your canvas, or bake transparent reference layers in one click.

![HandRef 3D hand model and pose controls](media/hand.png)

## Key Features

- **3 Hand Model Styles & 16 Pose Presets**: Pose one or both hands with **Realistic**, **Ball-Jointed (BJD)**, and **Planar (Faceted)** styles. Includes 16 everyday presets (Relaxed, Open, Flat, Fist, Point, Victory, OK, Like, Rock, Gun, Call me, Pinch, Claw, Cup grip, Pen grip, Blade), individual joint controls, boniness adjustment, and quick camera views.
- **Photo & Clipboard Hand Pose Recognition**: Extract a hand pose directly from a local photo or clipboard image and fit it onto the 3D hand rig.
  - On first use, click once in the studio to download the open-source MediaPipe `hand_landmarker.task` (Apache-2.0) into your local cache—this package intentionally omits bundled weights to stay lightweight and license-clean.
  - For personal non-commercial use, you may optionally place `posePrior.json` and `orderModel.json` manually into the external model directory shown in the studio for enhanced pose prior and finger occlusion ordering.
- **6 Cloth-Simulated Upper & Lower Garments**:
  - **Upper Body (3 garments)**: Shirt (men's/women's cut, slim/regular/loose fit, long/short sleeves, and individual unbuttoning from collar to hem), belted coat, and down jacket across multiple upper-body poses (stand, hands on hips, holding, reach, arm up, twist).
  - **Lower Body (3 garments)**: Pleated skirt (adjustable length, stiffness, and crease sharpness), long skirt, and trousers across standing, sitting, squatting, and kneeling poses, complete with real-time wind speed/direction controls and direct fabric dragging.
- **Shading Modes & Transparent Baking**: Switch between **Shaded**, **Two-tone**, and **Line art** views, adjust lighting direction, and bake the viewport directly onto a transparent canvas layer or export as PNG.
- **Live Floating Reference Cards**: Alongside the full studio dialog, open lightweight draggable **Hand** or **Garment** floating cards right over your canvas to orbit, cycle shading, reset camera, or bake while you draw.

## Garment Cloth Simulation

![Upper-body shirt cloth simulation with fit, sleeve length, and unbuttoning](media/shirt.png)

![Lower-body pleated skirt simulation with length, stiffness, and wind controls](media/pleated-skirt.png)

## How to Use

1. After installing and enabling the plugin, open **Reference → HandRef 3D Reference** in the top menu bar and choose:
   - **Open 3D Hand & Garment Studio**: Launch the full studio to pose hands, run photo hand tracking, simulate upper/lower garments, and bake to canvas.
   - **Hand Reference Floating Card**: Open a live interactive 3D hand reference card over the canvas.
   - **Garment Reference Floating Card**: Open a live interactive 3D garment reference card over the canvas.
2. Adjust the camera angle and shading mode, then click **Bake to Canvas** to insert a transparent reference layer into your active document.

## Open-Source Licenses & Acknowledgments

- **HandRef**: Copyright © 2026 moayuisuda ([handref.top](https://handref.top/)), original code licensed under the **Apache License 2.0**.
- **Hand Mesh (`assets/hand-right.glb`)**: 25-joint generic hand from [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles) (Copyright © 2019 Amazon, **MIT License**), mirrored at runtime for the left hand.
- **Lower-Body Mesh & Collision Data (`assets/legs.glb`, `assets/legs.json`)**: Built from [MakeHuman](https://github.com/makehumancommunity/makehuman) community assets (**CC0 1.0 Universal**).
- **Lower-Body Pose References**: Seated and kneeling presets draw on the [CMU Motion Capture Database](https://mocap.cs.cmu.edu/) (*The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.*).
- See `LICENSE` and `NOTICE` inside the plugin package for complete license texts and third-party notices.
