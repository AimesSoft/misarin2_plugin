# Minecraft 3D 参考模型 (`minecraft-bedrock-3d`)

MisaRin2 官方 Minecraft 3D 皮肤与基岩版模型实时参考插件。

## 主要功能

- 将当前绘画画布实时映射为 Minecraft 皮肤与基岩版模型贴图
- 内置 Steve、Alex、方块模型（`assets/models/`）及自定义基岩版 JSON 模型导入
- 提供可拖拽悬浮 3D 视口、六视图切换与相机重置
- 内置 42 组姿势动画预览（`assets/animations/dfsteve_armor.animation.json`）与云层环境贴图（`assets/clouds.png`）
- 支持宣传图级光照烘焙，可一键插入画布图层或导出 PNG

## 菜单入口

位于子菜单 **Minecraft 3D 参考模型**：

- **Steve 模型** (`open_steve`)
- **Alex 模型** (`open_alex`)
- **方块模型** (`open_cube`)
- **导入模型…** (`import_model`)

## 声明权限

- `host3d`
- `canvas.read_texture`
- `canvas.insert_layer`
- `ui.floating_card`
- `ui.modal`
- `file.pick`
- `file.save`
