# MisaRin2 官方插件仓库

MisaRin2 的官方插件、笔刷包与调色板仓库及分发索引。客户端插件商店读取根目录的 [`plugins.json`](plugins.json)，并直接下载 [`dist/`](dist/) 下的 `.msr` 归档包（支持 JS 脚本插件、`.mrb` / `.kpp` / `.bundle` / `.myb` 笔刷包与 `.json` / `.gpl` / `.ase` 调色板包）。

## 现有插件与笔刷包

### 脚本插件

| 插件 | ID | 分类 | 说明 |
| --- | --- | --- | --- |
| [3D 人头绘制参考](plugins/anime-head-3d) | `anime-head-3d` | `3d` | 净室原创九风格混合 3D 人头（18 组形态键、零重叠左右独立 UV）与经典 6×7 视角形变人头，支持 Face Mixer 混血、七大部位五官调节、双光源阴影、同步四视图、全笔刷直绘与一键 LT 线稿网点提取 |
| [二次元人偶与打光参考](plugins/anime-pose-3d) | `anime-pose-3d` | `3d` | 六头身二次元 3D 参考人偶，支持多机位预设、三种渲染模式、六套打光环境与一键烘焙到画布图层 |
| [3D 艺术字生成器](plugins/cube-3d-text) | `cube-3d-text` | `3d` | 多对象 3D 像素与矢量艺术字排版工具，内置 18 套材质与 3 套字体，支持实时预览、插入图层与多格式导出 |
| [Minecraft 3D 参考模型](plugins/minecraft-bedrock-3d) | `minecraft-bedrock-3d` | `3d` | 将绘画画布实时映射为 Minecraft 皮肤与基岩版模型贴图，支持悬浮 3D 视口、六视图、42 组姿势动画与光照烘焙 |

### 官方笔刷包（CC-0 公有领域，共 275 支）

以下 4 套官方笔刷包均采用 **CC0 1.0 Universal (`CC-0-1.0`)** 公有领域授权（已严格剔除任何非 CC0 许可的笔刷文件），且自带配套笔尖与纸纹纹理，可独立安装并脱机完整使用：

| 笔刷包 | ID | 格式 | 笔刷数 | 许可 | 说明 |
| --- | --- | --- | --- | --- | --- |
| [现代画室综合笔刷包](brushes/studio-essentials-brushes) | `studio-essentials-brushes` | `kpp` | 117 | `CC-0-1.0` | 综合数字绘画笔刷，涵盖铅笔、勾线钢笔、马克笔、喷枪、油画混色、水彩与特效肌理 |
| [经典传统媒介笔刷包](brushes/classic-collection-brushes) | `classic-collection-brushes` | `kpp` | 131 | `CC-0-1.0` | 经典手绘与概念设计笔刷，涵盖炭笔、粉笔、鬃毛刷、像素点绘、排线与自然纹理 |
| [RGBA 厚涂油画笔刷包](brushes/rgba-impasto-brushes) | `rgba-impasto-brushes` | `kpp` | 6 | `CC-0-1.0` | 多色厚涂油画与刀画肌理笔刷，支持彩色印章与立体涂抹过渡 |
| [水彩与素描扩展笔刷包](brushes/watercolor-sketch-brushes) | `watercolor-sketch-brushes` | `kpp` | 21 | `CC-0-1.0` | 16 支水彩晕染/飞溅/基础 KPP 与 5 支 CC0 素描铅笔/湿画刮刀 MYB，含配套水彩纸纹理 |

### 官方调色板（CC-0 公有领域）

| 调色板 | ID | 格式 | 颜色数 | 许可 | 说明 |
| --- | --- | --- | --- | --- | --- |
| [韩系清透风（轻赛璐璐）通用色板](palettes/korean-sheer-cel-palette) | `korean-sheer-cel-palette` | `json` | 240 | `CC-0-1.0` | 8 类用途、80 套亮部／中间色／暗部三色组合，含 10 套肤色、20 套发色、16 套瞳色及腮红与唇色、服装、配饰、线稿和氛围用色 |

## 目录结构

```text
misarin2_plugin/
├── plugins/                     # JS 脚本插件（kind: "plugin"）
│   └── <id>/
│       ├── pack.json            # 插件清单（必填 id / name / version / main）
│       ├── main.js              # 脚本入口
│       ├── icon.svg             # 插件图标
│       ├── assets/              # 附带资源（可选）
│       ├── media/               # 详情页展示截图与 GIF 动图（可选，不打入 .msr）
│       └── README.md            # 插件详细说明（客户端详情窗口直接拉取并渲染）
├── brushes/                     # 笔刷包（kind: "brush_pack"，按需创建）
│   └── <id>/
│       ├── pack.json            # 笔刷包清单（必填 id / name / version，无需 main.js）
│       ├── icon.png             # 预览图标（可选；.kpp 可直接作为 PNG 预览图）
│       ├── media/               # 详情页笔触展示图与 GIF（可选，不打入 .msr）
│       ├── README.md            # 笔刷包详细说明（客户端详情窗口直接拉取并渲染）
│       ├── brushes/             # 笔刷文件（.mrb / .kpp / .bundle / .myb，也可置于根目录）
│       ├── tips/                # 配套笔尖资源（可选：.gbr / .gih / .vbr / .png / .svg）
│       └── patterns/            # 配套纸纹底纹（可选：.pat / .png）
├── palettes/                    # 调色板包（kind: "palette_pack"，按需创建）
│   └── <id>/
│       ├── pack.json            # 调色板清单（必填 id / name / version，无需 main.js）
│       ├── icon.png             # 色板图标（可选；submit_palette.py 可自动程序化生成）
│       ├── palette_lang.json    # 五语用途、色组与色名本地化映射表（可选）
│       ├── media/               # 详情页色卡预览图（可选，不打入 .msr）
│       ├── README.md            # 调色板详细说明（客户端详情窗口直接拉取并渲染）
│       └── palettes/            # 调色板文件（.json / .gpl / .ase / .aseprite）
├── dist/
│   └── <id>-<version>.msr       # 确定性 ZIP 归档（根目录包含 pack.json）
├── tools/
│   ├── pack.py                  # 全仓打包与 plugins.json 索引生成脚本
│   ├── submit_brush.py          # 本地笔刷一键打包提交脚本
│   └── submit_palette.py        # 本地调色板一键打包提交脚本
└── plugins.json                 # 插件、笔刷包与调色板市场索引（含 kind / package / path / sha256 / size）
```

## 笔刷包（`.mrb` & `.kpp` / `.bundle` / `.myb`）上传与打包指南

本仓库原生支持分发 MisaRin2 笔刷（`.mrb`）与通用笔刷预设（`.kpp`、`.bundle`、`.myb` 及配套笔尖/纸纹资源）。笔刷包无需编写 `main.js`，安装后由客户端自动导入笔刷库。

### 方式一：使用 `tools/submit_brush.py` 一键提交（推荐）

准备本地的 `.mrb` / `.kpp` / `.bundle` / `.myb` 文件（可同时传入多个文件或包含笔尖/纸纹的目录），在仓库根目录运行：

```sh
# 1. 提交 MisaRin2 .mrb 笔刷包
python3 tools/submit_brush.py \
  --id my-ink-brushes \
  --name "日系勾线笔刷包" \
  --author "你的名字" \
  --version 1.0.0 \
  --license CC-0-1.0 \
  --description "包含勾线、草稿与排线 3 支常用笔刷" \
  --icon ./preview.png \
  ./ink.mrb ./sketch.mrb ./hatch.mrb

# 2. 提交 .kpp / .bundle / .myb 笔刷包（未指定 --icon 时自动取首张 .kpp 作为 icon.png）
python3 tools/submit_brush.py \
  --id watercolor-pack \
  --name "水彩笔刷包" \
  --author "你的名字" \
  --license CC-0-1.0 \
  --description "水彩晕染与纸纹笔刷合集" \
  ./watercolor.kpp ./wash.kpp ./tips_dir/ ./patterns_dir/
```

常用可选参数：
- `--version <semver>`：版本号，默认 `1.0.0`。
- `--license <spdx>`：可选开源/公有领域许可标识（如 `CC-0-1.0`），会保留并输出到 `plugins.json`。
- `--icon <path>`：自定义图标（`.png` / `.svg`，上限 `512 KiB`）。省略时，若输入包含 `.kpp` 或含预览图的 `.bundle`，脚本会自动提取并生成 `icon.png`。
- `--force` / `-f`：目标 `brushes/<id>/` 已存在时覆盖更新。
- `--dry-run`：仅校验输入文件并打印即将生成的 `pack.json` 与拷贝计划，不改动磁盘。

脚本会自动完成以下工作：
1. 将笔刷及配套 `.gbr` / `.gih` / `.pat` / `.png` / `.svg` 资源整理拷贝至 `brushes/<id>/`；
2. 自动识别 `brush_format`（仅 `.mrb` -> `"mrb"`；仅 `.kpp`/`.bundle`/`.myb` -> `"kpp"`；混合 -> `"mixed"`）并统计 `brush_count`（对 `.bundle` 会打开 ZIP 精确统计内部 `.kpp`/`.myb` 数量）；
3. 生成标准 `brushes/<id>/pack.json`（默认 `"kind": "brush_pack"`、`"category": "brush"`、`"minHostVersion": "0.7.0"`，保留 `"license"`）；
4. 自动调用 `tools/pack.py` 生成 `dist/<id>-<version>.msr`（校验 `.msr` ≤ `32 MiB`、图标 ≤ `512 KiB`）并刷新根目录 `plugins.json`。

### 方式二：手动创建 `brushes/<id>/` 目录

在 `brushes/<id>/` 下放入笔刷文件与 `pack.json`（仅 `id`、`name`、`version` 为必填字段，`brush_format` 与 `brush_count` 可由 `pack.py` 自动识别，也支持在 `pack.json` 中显式指定 `brush_format` 与 `license`）：

```json
{
  "schema_version": 1,
  "id": "my-ink-brushes",
  "name": "日系勾线笔刷包",
  "author": "你的名字",
  "version": "1.0.0",
  "description": "包含勾线、草稿与排线 3 支常用笔刷",
  "license": "CC-0-1.0",
  "kind": "brush_pack",
  "category": "brush",
  "minHostVersion": "0.7.0",
  "icon": "icon.png"
}
```

随后运行 `python3 tools/pack.py` 打包并更新索引即可。

## 分组调色板

JSON 调色板在 `colors` 中用 `category` 标注用途，用 `group` 区分同一用途的不同配色。将同一套颜色连续排列，`tone` 依次填 `light`（亮部）、`midtone`（中间色）、`shadow`（暗部）。`name` 可填写每块颜色的具体画法。

```json
{
  "name": "人物配色",
  "colors": [
    { "hex": "#EBF5FF", "category": "头发", "group": "冰蓝", "tone": "light", "name": "发梢与反光" },
    { "hex": "#C7E4FA", "category": "头发", "group": "冰蓝", "tone": "midtone", "name": "发束底色" },
    { "hex": "#9ABCE0", "category": "头发", "group": "冰蓝", "tone": "shadow", "name": "发根与内层" }
  ]
}
```

多语言插件可在 `pack.json` 设置 `"palette_i18n": "palette_lang.json"`。在 [翻译表示例](palettes/korean-sheer-cel-palette/palette_lang.json) 的 `palettes.default` 下，`categories` 和 `groups` 分别以原始用途名和色组名为键，`swatches` 以 HEX 色值为键。亮部、中间色和暗部的标签由客户端翻译。

## 打包与校验

修改或新增插件/笔刷包后，在仓库根目录运行：

```sh
python3 tools/pack.py
```

脚本会：
1. 校验每个 `plugins/<id>/pack.json`（必填 `id` / `name` / `version` / `main`，默认 `"kind": "plugin"`）；
2. 若存在 `brushes/` 目录，校验每个 `brushes/<id>/pack.json`（必填 `id` / `name` / `version`，至少包含一个 `.mrb` / `.kpp` / `.bundle` / `.myb` 笔刷文件，自动补齐默认 `"kind": "brush_pack"`、`"category": "brush"`、保留 `"license"`、自动识别 `brush_format` 与 `brush_count`）；
3. 严格校验每个图标文件不超过 `512 KiB`、单个详情展示媒体（`media/` 下的截图与 GIF）不超过 `12 MiB` 且每个打包产出的 `.msr` 文件不超过 `32 MiB`（与客户端 `MAX_PACKAGE_BYTES` 保持一致）；
4. 将所有插件与笔刷包分别打包为确定性 ZIP 归档 `dist/<id>-<version>.msr`（`pack.json` 位于归档根目录，自动排除隐藏文件与 `media/` / `screenshots/` 展示目录以保持下载轻量），自动补充 `readme`、`repository` 与 `media` 元数据，并重新计算 `sha256` 与 `size` 写入 `plugins.json`。

提交变更（或发起 PR）时，请一并提交 `brushes/<id>/`（或 `plugins/<id>/`）、`dist/*.msr` 与 `plugins.json`。
