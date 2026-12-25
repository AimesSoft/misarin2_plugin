# HandRef 3D 手部与服装参考（`handref-3d`）

面向绘画创作的 3D 手部姿势与服装褶皱参考插件，基于开源项目 [HandRef](https://handref.top/) 深度集成至 MisaRin2 原生 3D 视口。你可以在作画时随时摆出手势、研究衣褶在关节与姿态下的自然垂落，并通过活体悬浮参考小窗或一键透明底烘焙辅助起稿与上色。

![HandRef 3D 手部模型与手势控制](media/hand.png)

## 核心功能

- **手部 3 种体型风格与 16 套手势预设**：支持单手或双手同时摆放，提供 **写实（Realistic）**、**球关节人偶（BJD）** 与 **分面体块（Planar）** 三种风格，内置放松、张开、握拳、指点、剪刀手、OK、点赞、握杯、握笔等 16 套常用手势预设，并支持关节细调、骨感（Boniness）与多角度机位快捷切换。
- **照片 / 剪贴板一键识手**：支持从本地照片或剪贴板截图识别手部姿态并自动拟合到 3D 手部模型。
  - 首次使用时可在工作台内**一键在线下载**开源 MediaPipe `hand_landmarker.task`（Apache-2.0）到本地缓存目录，本插件包本身不内置模型权重以保持体积精简与协议纯净。
  - 若你在个人非商用场景下需要更强的姿态先验与手指遮挡排序，也可手动将 `posePrior.json`、`orderModel.json` 放入宿主提示的外置模型目录中自动加载。
- **上下装 6 款服装布料模拟**：
  - **上装 3 款**：衬衫（可调男女版型、松紧合身度、长/短袖及从领口到下摆逐颗解扣）、系带大衣、羽绒服；支持站立、叉腰、托举、伸手、抬臂、扭身等多种上身姿态。
  - **下装 3 款**：百褶裙（可调裙长、硬挺度、褶皱锐利度）、长裙、长裤；搭配站立、侧坐、并膝坐、蹲姿、W 坐、正座等下身姿态，并支持风力大小与风向实时调节及鼠标直接拖拽拉扯布料。
- **多着色模式与一键烘焙**：支持 **体积明暗（Shaded）**、**二分影调（Two-tone）** 与 **线稿（Line art）** 三种观察视图，可调节光源方向并将当前画面以**透明背景**一键烘焙插入画布新图层或导出为 PNG。
- **活体悬浮参考小窗**：除完整工作台外，可在画布上方直接打开轻量的「手部参考悬浮小窗」或「服装参考悬浮小窗」，边画边 360° 轨道旋转、快速切换着色模式、复位机位或一键烘焙入画布。

## 服装布料模拟效果

![上装衬衫布料模拟：版型、袖长与逐颗解扣](media/shirt.png)

![下装百褶裙模拟：裙长、布料硬挺度与风场控制](media/pleated-skirt.png)

## 使用方式

1. 安装并启用插件后，在顶部菜单栏 **参考 → HandRef 3D 参考** 中选择：
   - **打开 3D 手部与服装工作台**：进入完整 3D 工作台，切换手部 / 上装 / 下装、摆姿势、照片识手、调节布料风场并烘焙到画布。
   - **手部参考悬浮小窗**：在画布上方打开实时交互的 3D 手部悬浮卡片。
   - **服装参考悬浮小窗**：在画布上方打开实时交互的 3D 服装悬浮卡片。
2. 在悬浮小窗或工作台中调整好角度与着色模式后，点击 **烘焙到画布** 即可生成透明底参考图层。

## 开源协议与致谢

- **HandRef 原作**：Copyright © 2026 moayuisuda（[handref.top](https://handref.top/)），原始代码采用 **Apache License 2.0** 协议。
- **手部基础网格（`assets/hand-right.glb`）**：来自 [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles)（Copyright © 2019 Amazon，**MIT** 协议），左手在运行时镜像生成。
- **下身基础网格与碰撞数据（`assets/legs.glb`、`assets/legs.json`）**：基于 [MakeHuman](https://github.com/makehumancommunity/makehuman) 社区资产构建（**CC0 1.0** 公有领域）。
- **下身动作姿态参考**：部分坐姿与跪姿参考了 [CMU Motion Capture Database](https://mocap.cs.cmu.edu/)（*The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.*）。
- 详细授权条款与第三方声明请参阅插件包内的 `LICENSE` 与 `NOTICE` 文件。
