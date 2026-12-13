# 3D 艺术字生成器（`cube-3d-text`）

多对象 3D 像素与矢量艺术字排版插件。内置 18 套风格材质与 3 套精选字体，并支持导入本地 TTF 字体与自定义贴图，实时拖拽预览后可一键插入画布图层或导出常见 3D 模型与高清 PNG。

![3D 艺术字实时旋转与风格材质切换演示](media/demo.gif)

## 核心功能

- **多对象 3D 文字排版**：可在同一场景中添加多个 3D 文字对象，分别设置文字内容、字号、挤出厚度、字距、描边粗细与三维位移/旋转。
- **18 套内置风格材质**：内置 `crystal`、`cherry`、`grass`、`deepdark`、`snow`、`winter`、`cracked`、`atmosphere`、`education` 以及多套多彩渐变材质，并支持为前/后/上/下/左/右/描边 7 个面独立配置颜色或自定义贴图。
- **内置与自定义字体**：附带 `REEJI-TaikoMagicGB-Flash`、`HYLiLiangHeiJ`、`Unifont ASCII` 3 套内置字体，同时支持读取系统字体或直接转换导入 `.ttf` 字体文件。
- **实时预览与高清输出**：支持实时拖拽轨道视角、调节 FOV 与 2× 超采样抗锯齿（SSAA），可一键插入当前画布图层，或导出为 **PNG / GLB / glTF / OBJ / STL**。

## 内置风格材质预览

![内置精选 3D 艺术字风格材质](media/materials.png)

## 使用方式

1. 安装并启用插件后，在菜单栏 **文字 → 3D 艺术字生成器…**（或插件管理中的快捷按钮）打开生成器窗口。
2. 输入标题文字，挑选内置字体与材质预设，并在预览区拖拽旋转到合适角度。
3. 点击 **插入画布** 即可直接生成透明背景艺术字图层，或选择导出 PNG / 3D 模型文件。

## 相关链接

[在 GitHub 查看源码与素材](https://github.com/AimesSoft/misarin2_plugin/tree/main/plugins/cube-3d-text)
