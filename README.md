<div align="center">

<img src="assets/readme/hero.jpg" width="100%" alt="create-logo-motion：ImageGen · SVG · Motion · Source">

[![Codex Skill](https://img.shields.io/badge/Codex-Skill-99CAEB?style=flat-square&logo=openai&logoColor=white)](#安装到-codex)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](#环境与依赖)
[![Preview](https://img.shields.io/badge/Preview-1080p%20%C2%B7%2060fps-1F8A8A?style=flat-square)](#交付物)
[![Master](https://img.shields.io/badge/Master-4K%20%C2%B7%20120fps-7C5BD6?style=flat-square)](#交付物)
[![License](https://img.shields.io/badge/License-MIT-2F81F7?style=flat-square)](LICENSE)

**把品牌构想做成可编辑的矢量标识，再把它变成一段连贯的出场动画。**

为 Codex 编写的技能：ImageGen 概念探索 → SVG 重建 → 逐帧渲染 → 源码交付。

[安装](#安装到-codex) · [用法](#在-codex-中使用) · [示例工程](#示例工程boatylab) · [目录结构](#目录结构) · [技能说明](SKILL.md)

</div>

## 它解决什么

Logo 项目最费时的往往不是"画一张图"，而是**图 → 矢量 → 动效 → 可维护源码**这四段之间的交接：概念稿没法改字距，PNG 没法做遮罩动画，剪好的视频又没法回溯参数。

这个技能把四段串成一条可回溯的流水线，每一段的产物都能被下一段直接使用，也能单独返工。

| 你手上是什么 | 从这里进场 | 拿到的交付物 |
| --- | --- | --- |
| 一个品牌名和设计需求 | ImageGen 探索构图、字形与品牌意象 | 概念图与选定方向 |
| PNG、截图或定稿图 | 用贝塞尔路径重建字形，为可动画部件设稳定 ID | 可编辑 SVG 与透明高清 PNG |
| SVG 或现有动画工程 | 设计出场节奏，或调整已有的时间线、描线与尾效 | MP4 预览、视频母版与可复现源码 |

## 工作流

<div align="center">
  <img src="assets/readme/pipeline.svg" width="100%" alt="工作流：ImageGen 概念 → SVG 重建 → 动效渲染 → 交付">
</div>

每一段都可以单独进入：只要求改尾段节奏时，读现有参数即可，不重跑概念与矢量阶段。

## 交付物

| 输出 | 默认规格 | 说明 |
| --- | --- | --- |
| 快速预览 | 1920 × 1080 · 60 fps MP4 | 用于评审与聊天中预览 |
| 高质量母版 | 3840 × 2160 · 120 fps MP4 | 直接逐帧渲染，不靠插帧放大 |
| 矢量与静帧 | 真正 SVG + 透明 PNG | 路径可编辑，不是把位图塞进 `<image>` |
| 源码包 | 素材、渲染入口、参数、依赖 | 全部相对路径，附中文维护说明 |
| 声音 | 默认静音 | 未要求时不加音轨 |

> 只生成了预览就标"预览"，不会因为配置里写着 4K120 就当母版已经导出。

## 安装到 Codex

把包含 `SKILL.md` 的目录命名为 `create-logo-motion`，放进 Codex 用户技能目录：

| 系统 | 技能文件位置 |
| --- | --- |
| Windows | `%USERPROFILE%\.codex\skills\create-logo-motion\SKILL.md` |
| macOS / Linux | `~/.codex/skills/create-logo-motion/SKILL.md` |

```bash
git clone https://github.com/W-Boat/create-logo-motion.git \
  ~/.codex/skills/create-logo-motion
```

如果配置了 `CODEX_HOME`，使用其下的 `skills/create-logo-motion/`。安装后在下一轮对话里输入 `$create-logo-motion` 即可。

## 在 Codex 中使用

**从品牌描述开始**

> `$create-logo-motion` 为 Northline 设计一个带方向感的字标。先探索字形与负形，选定后重建 SVG，并制作一段 5 秒的静音出场动画。

**带自己的图来**

> `$create-logo-motion` 把我上传的 PNG 重建成可编辑 SVG，保留字距和轮廓。先给 1080p / 60 fps 预览，再输出 4K / 120 fps 母版。

**微调已有工程**

> `$create-logo-motion` 读取现有 SVG 和动画配置，把尾段描线放慢，保留字标与开场节奏，更新渲染参数和维护说明。

新项目默认 `style: none`，不会自动加蓝色、圆润小写或水波。需要克制的几何字形和简洁动效时可指定 [`minimal-tech`](styles/minimal-tech/STYLE.md)；要复现下面的示例工程则指定 [`boatylab`](references/boatylab-preset.md) 预设。

## 示例工程：Boatylab

<div align="center">
  <img src="assets/examples/boatylab/boatylab-wave-flow.gif" width="86%" alt="Boatylab 出场动效：帆形字母的白色字标出现，下方浅蓝尾波从左到右描绘，最后 1 秒开始流动">
  <br>
  <sub>Boatylab · 5.2 秒出场：帆形字母登场 → 尾波描绘 → 停留在流动（1280 × 720 · 30 fps 预览）</sub>
</div>

这个示例演示帆形字母 `a` 的等比例出场、下方波线的弧长描绘，以及静止到流动的平滑衔接：母版 624 帧，预览 312 帧，全静音。静帧参考见[尾波开始流动前的画面](assets/examples/boatylab/reference-before-flow.png)。

```bash
cd assets/examples/boatylab
python -m pip install -r requirements.txt
python render.py --preview --output output/preview.mp4      # 1080p · 60fps
python render.py --output output/master-4k120.mp4           # 4K · 120fps
```

参数含义、时间节点与回退方案见[工程维护手册](assets/examples/boatylab/maintenance.md)和[项目预设](references/boatylab-preset.md)。

## 目录结构

```text
create-logo-motion/
├── SKILL.md                          # 技能主流程（7 个阶段）
├── LICENSE                           # MIT
├── agents/openai.yaml                # Codex 界面描述与调用策略
├── assets/
│   ├── icon.svg                      # 技能图标
│   ├── readme/                       # README 用的横幅、流程图与署名徽章
│   ├── templates/                    # 新项目的维护说明模板
│   └── examples/boatylab/            # 可运行的完整示例工程
│       ├── render.py                 # 逐帧渲染入口
│       ├── config.json               # 时间线与配色参数
│       ├── assets/*.svg              # 可编辑字标
│       ├── boatylab-wave-flow.gif    # 5.2 秒预览（1280×720 · 30fps）
│       ├── reference-before-flow.png # 流动前的静帧
│       └── maintenance.md            # 示例工程的维护手册
├── references/                       # 概念、动效、维护、预设四份参考
├── scripts/
│   ├── project.py                    # 初始化项目 / 切换 style
│   └── inspect_assets.py             # SVG 与视频规格检查
└── styles/minimal-tech/              # 可选风格：STYLE.md + style.json
```

## 环境与依赖

- **Python 3.10+**
- **Cairo 动态库**（示例渲染用 `cairocffi`）
- **FFmpeg**（编码 MP4；示例用 `libx264`）

检查交付物规格：

```bash
python scripts/inspect_assets.py --svg path/to/logo.svg
python scripts/inspect_assets.py --video path/to/master.mp4 \
  --width 3840 --height 2160 --fps 120 --duration 5.2
```

新建项目或切换风格偏好：

```bash
python scripts/project.py init --output ./my-brand --brand MyBrand --style none
python scripts/project.py init --output ./boatylab --preset boatylab
python scripts/project.py style --project ./my-brand --style minimal-tech
```

## 深入阅读

| 文档 | 什么时候读 |
| --- | --- |
| [ImageGen 与 SVG](references/imagegen-to-svg.md) | 需要新概念、把位图转成矢量时 |
| [动效实现](references/motion.md) | 设计出场节奏、描线与尾段流动时 |
| [日常维护](references/maintenance.md) | 交付、版本变更、回退时 |
| [Boatylab 预设](references/boatylab-preset.md) | 复用或继续打磨 Boatylab 工程时 |
| [minimal-tech](styles/minimal-tech/STYLE.md) | 需要极简科技风格默认值时 |

## 许可

[MIT](LICENSE) © 2026 W-Boat。个人与商业项目都可直接用，保留版权与许可声明即可。

---

<div align="center">

<a href="references/boatylab-preset.md"><img src="assets/readme/powered-by-boatylab.svg" height="34" alt="powered by boatylab"></a>

**Powered by [Boatylab](references/boatylab-preset.md)** — 帆船字标、尾波时间线与这套克制风格，都在 Boatylab 品牌工程里被打磨过一遍。

<sub>由 [W-Boat](https://github.com/W-Boat) 维护 · [MIT 许可](LICENSE) · 欢迎 issue 与 PR</sub>

</div>
