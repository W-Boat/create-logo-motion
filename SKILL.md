---
name: create-logo-motion
description: 制作和维护品牌 Logo 的完整流程：用 ImageGen 探索高质量概念，将选定方案重建为真正的 SVG，制作连续平滑的品牌出场视频，并交付可复现源码与日常维护说明。用于新 Logo、字母语义变形、PNG 转 SVG、品牌动效、4K 高帧率导出、现有 Logo 动效微调和工程维护。支持可选 minimal-tech 极简科技风格及独立 Boatylab 项目预设；未选择风格时不要自动套用。支持 Logo 动效参考分析与用户私有经验数据积累，不自动将经验提升为全局规则。
---

# Logo 设计、动效与维护

把概念、矢量母版、动画工程和维护资料作为同一项目推进。先识别本次需要修改的阶段，沿用已有有效成果，不要求每次重跑全流程。

## 1. 识别入口与继承关系

| 输入或请求 | 从哪里开始 |
| --- | --- |
| 全新 Logo、尚无视觉方案 | 读取品牌信息与风格选择，进入 ImageGen 概念阶段 |
| 已选定 PNG，需要 SVG | 检视原图，直接重建矢量 |
| 已有 SVG 或动画源码，调整字形、尺寸、时序或尾效 | 读取当前文件，在相应源码层修改 |
| 只要求记录流程、创建规范或维护指南 | 编写相应资料，不额外生成图片或视频 |

读取用户最新要求与当前源文件，区分“用户明确确认”“最新交付基线”和“尚未选定的探索”。使用最新指令覆盖旧的冲突偏好；不要把一次交付自动称为用户最终验收。

已有可编辑 SVG/代码时，优先编辑它。仅在用户要求新概念、图像重设计或位图编辑时重新使用 ImageGen。不要把代码动效微调变成一次图像生成。

## 2. 选择可选 style 与项目 preset

分开记录三层：通用流程、可选视觉风格、具体品牌工程。使用以下选择规则：

- `style: none`：不挂载视觉风格。沿用已有品牌规范，或按本次 brief 制定方案；不要自动加入蓝色、圆润小写、船帆或水波。
- `style: minimal-tech`：读取 [STYLE.md](styles/minimal-tech/STYLE.md) 与 [style.json](styles/minimal-tech/style.json)。用户说“极简大厂风”“这次的科技风格”时可据此选择。
- `preset: boatylab`：读取 [项目预设](references/boatylab-preset.md)，复用 `assets/examples/boatylab/` 的最新交付工程。只在复用 Boatylab 本身时复制其字形和资源。
- 用户只说“参考 Boatylab 的风格”时挂载 style，另行设计新品牌；不要复制 Boatylab 的名称、船帆字母或专属波线参数。

新项目未指定风格时选择 `none`。同一项目已有明确 style 时继承它；用户明确卸载时清除风格默认值。已形成的品牌资产仍是项目自己的资产，卸载 style 本身不重画已交付 Logo。

按“本次用户指令 → 当前项目明确约束 → 选中的 style 默认 → 通用技术默认”的优先级解决冲突。只在加载 style 时读取其细节；不要把可选参考偷偷当成全局要求。

## 3. 建立可追溯项目

记录品牌名称与大小写、用途、语义元素、字形偏好、禁改部件、目标风格、当前阶段、源文件、时间线和导出规格。仅对真正阻碍工作的信息提问；可逆的常规选择按上下文推进。

需要新目录时使用 `scripts/project.py`。把 `<skill-dir>` 替换为当前安装路径，选用用户授权的输出目录：

```bash
python <skill-dir>/scripts/project.py init --output /path/project --brand MyBrand --style none
python <skill-dir>/scripts/project.py init --output /path/project --brand MyBrand --style minimal-tech
python <skill-dir>/scripts/project.py init --output /path/boatylab --preset boatylab
python <skill-dir>/scripts/project.py style --project /path/project --style none
```

将 `project.json` 用作风格选择、输入与来源记录。其 `style_defaults` 是可替换的偏好快照，用户覆盖值放入 `overrides`；具体渲染参数以项目实际使用的 `config.json` 为准。切换 style 只更换偏好记录，不直接修改现有 SVG 或渲染配置。用户明确要求重新套用风格时，再按范围修改这些文件。

### 用户经验读取与保存

读取 [用户经验数据工作流](references/experience-data.md)。若用户未退出记录，在制作/维护前按当前项目 ID、挂载 style 和任务标签查询 `data/` 中有关记录；不读取无关项目历史。用户明确反馈、实际诊断、验证修正或阶段交付后，按该文档写入 `failure`、`critique` 或 `retrospective` 记录，区分假设、测试和用户认可。默认仅项目内复用；只有得到明确复用许可且有证据的经验才进入跨项目查询。不得自动改写通用方法或 style。只读环境使用用户授权的独立可写数据路径；无法持久化时说明，不虚称记录成功。发布 Skill 时排除真实数据。

## 4. ImageGen 概念 → 真正 SVG

进入此阶段时读取 [概念与矢量工作流](references/imagegen-to-svg.md)。调用当前环境的 ImageGen 技能与内建工具，遵守实际可用参数；不要把提示词字段假装成工具参数，也不要无故切换到收费 API/CLI 路径。

在提示词中写明精确名称、主体含义、字形偏好、构图、颜色与交付用途。先建立清楚、可读、可矢量化的结构，再考虑展示质感。检查生成结果的拼写、负形、字距和语义，做有针对性的迭代。

选定方案后，用贝塞尔路径重建字形和图形，必要时把自动描摹作为草稿再清理。为字母、符号、船底等部件设置稳定 ID。输出的 SVG 必须具有实际矢量路径；把 PNG 放进 `<image>` 或 base64 不算完成转换。

保留已确认的字形比例，做光学对齐并在小尺寸与高分辨率下检查。以视觉叠图、轮廓和负形检查为主；数值检查不能替代审美判断。没有真实字体依据时描述字形特征，不编造字体名称或许可。

## 5. SVG → 连续动效

读取 [Logo 运动语言](references/logo-motion-language.md) 和 [动效制作](references/motion.md)。新动效设计或明确研究参考时，读取 [Logo 原片研究](references/logo-reference-analysis.md)，区分实际观察、官方说明和实现推断；不要把研究扩展成整部宣传片拆解。从品牌含义设计一个连贯动作，先做可播放预览，再精修关键转折。用连续时间函数直接计算帧；让位置、速度和需要时的加速度在衔接处连续。

默认保护字形几何，优先使用遮罩、透明度、等比缩放及有限位移。对现有工程的局部修改只改相应参数或函数。沿用已确认部分，观察新动作与前后段的连接。

按用户要求选择尾段：`off`、`draw-hold` 或 `draw-flow`。这些是可选动作模式，不代表所有品牌都应有水波。需要描线时先固定整条路径，再按弧长揭示；需要流动时在描绘完成后平滑接入行波，并保持字标稳定。

复用 Boatylab 时执行其项目时间线与参数，而不是用新构图替换它。用户说“最后那一秒流动”时，把真正的曲线流动加入对应尾段；不要只用扫光代替波峰移动。

## 6. 导出、检查与交付

使用下面的技术默认，允许用户目标平台与规格覆盖它们；这些规格不依赖是否挂载视觉 style：

| 输出 | 默认 |
| --- | --- |
| 快速预览 | 1920 × 1080 / 60 fps MP4 |
| 高质量母版 | 3840 × 2160 / 120 fps，直接逐帧渲染 |
| 快速聊天预览 | 可选 GIF，1280 宽 / 30 fps，不作为流畅度或色彩母版 |
| 矢量与静帧 | 真正 SVG、透明版本与所需的高分辨率 PNG |
| 时长与声音 | 按叙事设置时长；未要求声音时输出静音 |

渲染真实目标规格并检查完成状态、帧率、分辨率、时长和帧数。若只生成预览，就如实标记“预览”；不得把配置里写着 4K120 当作已导出母版。

按需运行结构检查：

```bash
python <skill-dir>/scripts/inspect_assets.py --svg /path/logo.svg
python <skill-dir>/scripts/inspect_assets.py --video /path/master.mp4 --width 3840 --height 2160 --fps 120 --duration 5.2
```

再检查实际画面：开场、衔接、描线中段、流动启动和最后相邻帧。维护既有工程时比较被要求保留的区域与阶段，确认局部调整没有改变它们。已充分验证后停止重复测试。

交付可播放预览、最终视频、矢量源文件、静帧和完整源码包。源码至少包含相对路径的素材、渲染入口、参数、依赖与中文维护说明。用户要“全部文件”时另外给总包。按当前环境要求持久保存实际交付物并返回可用链接；不要把临时目录当成永久交付。

## 7. 日常维护

维护请求到来时读取 [维护工作流](references/maintenance.md)，先读取当前工程而不是根据文件名或旧记忆重建。调速优先改时间参数，调位置与线宽优先改几何参数，改字形时才修改 SVG。保持参数含义、参考坐标、组件 ID 和渲染入口稳定。

保留一个可回退的交付基线，记录本次变化及实际检查范围。更新源码包、说明和相关输出，防止视频与源码不一致。若只是记录偏好或流程，更新文档与项目记录即可，不额外渲染。

## 8. 用户数据与 Skill 升级

把真实失败经验、审美诊断和项目复盘留在用户 data，而不是公开规则。只有用户明确要求修改通用方法或可选 style 时才按 Skill 维护流程更新对应文档；项目参数仍留在项目内。升级时保留用户数据，干净发行包不得包含个人记录。

## 资源索引

- [ImageGen 与 SVG](references/imagegen-to-svg.md)：新概念、位图转矢量时读取。
- [动效实现](references/motion.md)：设计与修改动画时读取。
- [日常维护](references/maintenance.md)：维护、交付与版本变更时读取。
- [minimal-tech style](styles/minimal-tech/STYLE.md) 与 [机器可读默认](styles/minimal-tech/style.json)：仅挂载该风格时读取。
- [Boatylab 项目预设](references/boatylab-preset.md)：仅复用具体 Boatylab 工程时读取。
- `assets/templates/project-maintenance.md`：写入新项目的维护说明起点；交付前补全实际入口和文件。
- `assets/examples/boatylab/`：可复制运行的最新 Boatylab 工程，不包含大型视频二进制。

- [Logo 运动语言](references/logo-motion-language.md)：选择核心动作、连续性、节奏及主次关系。
- [Logo 原片研究](references/logo-reference-analysis.md)：Logo 参考的证据分级、片段拆解与迁移。
- [用户经验数据](references/experience-data.md)：私人经验的记录、读取、验证、复用与迁移；`scripts/experience.py` 提供本地 CLI，`data/README.md` 说明格式。
