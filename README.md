# MisaRin2 官方插件仓库

MisaRin2 的官方插件仓库与分发索引。客户端插件商店读取根目录的 [`plugins.json`](plugins.json)，并直接下载 [`dist/`](dist/) 下的 `.msr` 插件包。

## 现有插件

| 插件 | ID | 分类 | 说明 |
| --- | --- | --- | --- |
| [3D 艺术字生成器](plugins/cube-3d-text) | `cube-3d-text` | `3d` | 多对象 3D 像素与矢量艺术字排版工具，内置 18 套材质与 3 套字体，支持实时预览、插入图层与多格式导出 |
| [Minecraft 3D 参考模型](plugins/minecraft-bedrock-3d) | `minecraft-bedrock-3d` | `3d` | 将绘画画布实时映射为 Minecraft 皮肤与基岩版模型贴图，支持悬浮 3D 视口、六视图、42 组姿势动画与光照烘焙 |

## 目录结构

```text
misarin2_plugin/
├── plugins/
│   └── <id>/
│       ├── pack.json   # 插件清单
│       ├── main.js     # 脚本入口
│       ├── icon.svg    # 插件图标
│       ├── assets/     # 附带资源（可选）
│       └── README.md   # 插件说明
├── dist/
│   └── <id>-<version>.msr   # 插件归档（ZIP 格式，根目录包含 pack.json）
├── tools/
│   └── pack.py         # 打包与索引生成脚本
└── plugins.json        # 插件市场索引（含 package / path / sha256 / size）
```

## 打包与校验

修改或新增插件后，在仓库根目录运行：

```sh
python3 tools/pack.py
```

脚本会校验每个 `plugins/<id>/pack.json`，将插件目录打包为确定性 ZIP 归档 `dist/<id>-<version>.msr`（`pack.json` 位于归档根目录，自动排除隐藏文件），并重新计算 `sha256` 与 `size` 写入 `plugins.json`。提交变更时请一并提交 `dist/*.msr` 与 `plugins.json`。
