# Boatylab · 描绘后流动版

沿用上一版 First Light 的 Logo 入场和下方蓝浪描绘。蓝浪画完后短暂停留，最后一秒让波峰向右流动；末尾仍在运动。字标保持静止，完整波线持续可见。

## 文件

- `render.py`：完整动画渲染器。
- `config.json`：输出规格、时序、颜色、波线与流动参数。
- `assets/boatylab-rebuilt-white.svg`：原始矢量字标，包含船帆、蓝色船底及字母，不依赖字体。
- `reference-before-flow.png`：波线完整描绘、尚未流动时的构图参考。
- `requirements.txt`：依赖版本范围。
- `requirements-lock.txt`：本次导出所用的主要 Python 依赖版本。

## 运行

需要 Python 3.10+、命令行可调用的 FFmpeg，以及 Cairo 动态库。实际导出使用 Python 3.12。Linux 如缺少 Cairo，可安装系统的 `libcairo2`；macOS 可通过 Homebrew 安装 `cairo` 和 `ffmpeg`。

在本目录运行：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# 1080p / 60 fps 预览
python render.py --preview --output output/boatylab-wave-flow-preview.mp4

# 3840 × 2160 / 120 fps 母版
python render.py --output output/boatylab-wave-flow-4k120.mp4

# 查看流动前、流动中的静帧
python render.py --preview --frame 4.2 --output output/before-flow.png
python render.py --frame 5.0 --output output/flow-4k.png
```

Windows 虚拟环境的激活命令为 `.venv\Scripts\activate`。已有 Python 环境可直接安装依赖。

输出为 H.264 / yuv420p，无音轨。默认时长 **5.2 秒**；4K120 母版 **624 帧**，1080p60 预览 **312 帧**。每一帧都按连续时间函数直接渲染。GIF 用于快速预览，流畅度和细节以 MP4 为准。

## 时间安排

| 时间 | 内容 |
| --- | --- |
| 0–1.683 秒 | 原 First Light 入场 |
| 1.683–1.82 秒 | Logo 停稳 |
| 1.82–3.37 秒 | 固定波线从左向右描绘 |
| 3.37–4.20 秒 | 完整波线短暂停留 |
| 4.20–5.20 秒 | 波峰向右流动，前 0.28 秒柔和加速，结尾保持运动 |

`wake()` 在视频时长之外仍会继续生成流动效果。增加 `duration` 可以延长它；`wake_flow_start` 固定为 4.2 秒，不会随总时长自动后移。要提前接入流动，可减小 `wake_flow_start`；代码会确保它不早于描绘完成时刻。

## 常改参数

几何与速度均以 **1920 × 1080 参考坐标**表示，4K 导出时统一缩放，无需手动乘 2。

| 参数 | 默认值 | 用途 |
| --- | --- | --- |
| `width`, `height`, `fps` | 3840, 2160, 120 | 母版规格；`--preview` 覆盖为 1080p / 60 fps |
| `duration` | 5.2 | 总时长，单位秒 |
| `wake_start` | 1.82 | 下方波线开始描绘的时间 |
| `wake_duration` | 1.55 | 描绘耗时；减小会更快 |
| `wake_flow_start` | 4.2 | 流动开始的时间 |
| `wake_flow_ramp` | 0.28 | 从静止加速至设定速度的时间 |
| `wake_flow_speed` | 180 | 行波速度，参考像素/秒；正值向右，负值向左 |
| `wake_flow_strength` | 1.0 | 流动幅度权重，范围 0–1；0 为完全静止 |
| `wake_center_x` | 960 | 波线水平中心 |
| `wake_half_width` | 600 | 半宽，完整几何跨度为 1200 |
| `wake_y` | 678 | 垂直位置，增大则下移 |
| `wake_height` | 10 | 起伏幅度，减小更平缓 |
| `wake_core` | 1.15 | 线条核心的高斯宽度参数 |
| `wake_glow` | 3.9 | 柔和边缘的高斯宽度参数 |
| `wake_draw_feather` | 1.5 | 描绘前沿半羽化宽度 |
| `wake_final_strength` | 0.62 | 波线整体亮度权重 |
| `wake_color` | [153, 202, 235] | 波线 RGB 颜色 |

`wave_left` / `wave_right` 控制 Logo 内小蓝色船底；`wake_*` 控制整个字标下方的长波线。

请保留 `wake_start >= hold_time`、`wake_duration > 0`、`wake_flow_ramp > 0`，并使 `duration > wake_flow_start`，以便看到最后的流动。输出尺寸需要为偶数、16:9。不要修改 `hold_time` 来延长停留，它控制的是原入场动画的停帧位置。

## 实现方式

`render(t)` 沿用原版入场。`fixed_wake_field()` 缓存固定波线与弧长坐标，描绘阶段只推进弧长遮罩，与上一版一致。

`flow_distance(t)` 对五次平滑速度曲线进行积分，让运动从零速度平稳接入。`flowing_wake_alpha()` 推进原曲线中 `0.65*cos(2πz)` 部分的相位，保留较宽缓的 `0.35*cos(πz)` 部分作为基底；位移乘以固定的两端收敛包络，使波峰流动、两端保持原位。

波线的跨度、颜色、线宽与亮度权重固定。相位变化只作用于下方曲线。每一帧都合成到同一张干净的 Logo 静帧，不叠加上一帧的结果。

`--start` / `--stop` 可按绝对帧序号分段渲染，前闭后开。例如母版 `--start 504 --stop 624` 对应最后 1 秒。片段容器时间从 0 开始，画面仍按工程绝对时间计算。

## 核对

在 1080p 编码前原始帧上检查：入场、描绘、停留直到 4.2 秒的 12 个采样时刻与上一版逐像素一致；流动期间字标像素保持不变，画面变化仅位于下方波线；开始流动时衔接连续，最后相邻 120 fps 时间点仍在变化。H.264 和 GIF 压缩后的像素会有细微差异。
