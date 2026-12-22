[English](README.en.md)

# Scientific Research Skills

这是一组面向科研工作的 agent skills：深度读文献、写生命科学论文、制作出版级科研图，以及辅助中文专利工作台材料准备。

这些 skills 不是一次性问答 prompt，而是工作流。每个 skill 都定义了任务步骤、质量检查、工具不可用时的降级方式，以及对应科研场景里的判断标准，让 agent 更像一个研究助理，而不是普通聊天机器人。

## Skills 一览

| Skill | 最适合做什么 | 主要输出 |
| --- | --- | --- |
| `literature-mentor` | 快速筛选、导师式深读或研究复盘一篇论文 | 阅读模式选择、claim/证据链预检、逐图解释、批判性分析、最小复现、研究启发 |
| `scientific-paper-writing` | 写作或修改生命科学和组学论文 | 标题、摘要、IMRAD 章节、rebuttal、cover letter、润色、自查 |
| `scientific-figure-making` | 制作出版级科研图 | 图形设计方案、Python/R 作图代码、可投稿导出的图形规范 |
| `patent-workbench-skill` | 挖掘专利点、撰写技术交底书，并辅助草拟审查意见答复 | 专利点列表、现有技术对比、交底书草稿、OA 答复草稿、修订记录 |

## literature-mentor

### 简介

导师式文献阅读 skill。它通过 Zotero 或网络来源获取论文，并根据用户意图自动选择快速筛选、导师深读或研究复盘模式：可以先判断文章值不值得深读，也可以像研究生导师一样带用户逐图读文章，最后总结方法学价值、局限、最小复现实验和研究启发。

### 可以帮你做什么

- 根据题目、DOI 或 Zotero library 搜索论文。
- 自动选择阅读模式：快速筛选、导师深读或研究复盘；用户也可以显式指定模式。
- 阅读前先判断论文叙事类型：方法/工具型，还是科学发现型。
- 在概览前完成 3 件事预检：核心 claim、关键证据链、关键 baseline / prior work。
- 必要时先做 novelty 校准，查 2-3 篇最相关文献，避免把新数据、新群体或新包装误判为真正方法创新。
- 重建作者思考路径：从先前方法的失败模式、领域瓶颈和相邻领域启发，反推这篇论文的 idea 来源。
- 给出结构化概览：研究问题、背景缺口、核心创新、数据规模、技术路线，以及关键方法设计背后的逻辑。
- 一张图一张图解释，而不是只给一个浅层摘要。
- 解读图时综合三类信息源：图例、正文对应 Results/Methods 段落、表格或补充材料。
- 判断文字信息是否足够；如果必须看图片，会请用户上传图，而不是强行猜。
- 用四级证据标注区分：原文明确声称、相关文献已有结论、基于证据的合理推断、仍不确定的猜测。
- 讨论方法、局限、统计选择、过度解释风险，以及和牛基因组学/群体遗传学的关系。
- 最后输出凝练总结：问题是啥、解法是啥、发现个啥，以及这篇文章在领域里的位置。
- 主动提出研究生成性追问，帮助挖掘隐含假设、边界条件、失效场景，以及能否迁移到用户自己的数据。
- 设计一周最小复现实验和最强反例，帮助判断核心 claim 是否站得住。
- 基于最脆弱假设提出非增量 follow-up idea，而不只是简单换物种、换数据或加模块。

### 典型用法

```text
快速看下这篇论文值不值得读：...
```

```text
使用 literature-mentor 逐图解读这篇论文的 DOI：...
```

```text
研究复盘一下这篇文章，重点看核心 claim、脆弱假设、最小复现和 follow-up。
```

```text
请像导师一样带我读 Zotero 里的这篇论文，重点看方法和可迁移的研究思路。
```

### 与类似文献阅读 skill 的区别

| 对比对象 | 区别 |
| --- | --- |
| 通用论文总结器 | 不停留在摘要层面；会逐图停顿，让用户追问方法和概念。 |
| PDF chat 工具 | 会显式判断图例和正文是否足够；需要视觉证据时会要求上传图片。 |
| 类似 [`FeijiangHan/PaperForge`](https://github.com/FeijiangHan/PaperForge) 的论文批判框架 | 借鉴了 claim/证据链预检、脆弱假设、最小复现、最强反例和非增量 follow-up，但保留更深入的逐图交互式阅读框架。 |

### 参考来源

初版是围绕用户自己的工作流从零创建的：Zotero 支持的文献阅读、导师式解释、逐图停顿，以及结合群体遗传学背景的批判性分析。后续版本吸收了 [`FeijiangHan/PaperForge`](https://github.com/FeijiangHan/PaperForge) 的研究判断框架，加入阅读模式自动选择、阅读前 3 件事预检、novelty 校准、作者思考路径重建、四级证据纪律、一周最小复现、最强反例和非增量 follow-up。

## scientific-paper-writing

### 简介

生命科学论文写作 meta skill。覆盖从选题、标题、摘要、引言、方法、结果、讨论，到图表说明、引用管理、cover letter、rebuttal、投稿前自查、翻译和润色的完整论文工作流。

它特别适合生命科学和组学方向，尤其是动物基因组学、群体遗传学、驯化、适应、选择、渗入、景观基因组学、结构变异、泛基因组、imputation panel 和多组学整合。

### 可以帮你做什么

- 按证据优先逻辑起草或修改论文段落。
- 改标题、摘要、引言、方法、结果、讨论和图注。
- 润色段落，同时保留用户原意，减少 AI 味。
- 检查 claim 是否有数字、效应量、引用或明确证据支撑。
- 根据 reviewer psychology 准备 rebuttal 和 cover letter。
- 投稿前进行 manuscript self-review。
- 中英互译，同时保留科学表达的准确性。
- 根据任务路由到 `references/tasks/`，并用 `references/meta/` 中的横向规则约束输出。

### 典型用法

```text
使用 scientific-paper-writing 修改这段群体基因组学论文的 Results。
```

```text
请根据这些结果写一段保守的 Discussion，避免 over-claim。
```

```text
请用这个 skill 起草对 reviewer comment 2 的回复。
```

### 与类似论文写作 skill 的区别

| 对比对象 | 区别 |
| --- | --- |
| 通用 academic-writing prompt | 更关注生命科学证据链、reviewer cognition、保守 claim 和具体数据支撑。 |
| 普通润色工具 | 不只是让句子更顺；还会检查逻辑、证据、术语、数字和 over-claim 风险。 |
| 重型 multi-agent review 系统 | 保持轻量，通过任务路由处理问题，不默认引入打分 rubric 或大型 review team。 |
| 偏哲学/人文学术写作 skill | 围绕 IMRAD、数据驱动 claim、方法可复现性、审稿回复和组学论文规范设计。 |

### 参考来源

最早版本是领域化的 `animal-popgen-paper-writing`，v1 从 14 篇动物群体基因组学论文中提炼规则，后续扩展为 `life-sci-paper-writing`，最后成为 `scientific-paper-writing`。

| 参考来源 | 吸收的思想 |
| --- | --- |
| 顶尖机构写作和作图资源 | 更强的去 AI 味指导、不确定性表达、节奏变化和 Discussion 立场控制。 |
| [`Yuan1z0825/nature-skills`](https://github.com/Yuan1z0825/nature-skills) | Comment ID、rebuttal action tags、Hourglass check 和 section-move 参考。 |
| [`Imbad0202/academic-research-skills`](https://github.com/Imbad0202/academic-research-skills) | 审稿意见解码和 Devil's Advocate self-check。 |
| [`Galaxy-Dawn/claude-scholar`](https://github.com/Galaxy-Dawn/claude-scholar) | 一句话论证检查和 Claim Audit。 |

评估但没有采纳：[`lishix520/academic-paper-skills`](https://github.com/lishix520/academic-paper-skills)，因为它和生命科学论文写作不够匹配；大型 numeric rubric、多 agent review team、PPTX 汇报生成和通用 Data Availability 模块，因为它们会增加复杂度但不能改善核心写作流程。

## scientific-figure-making

### 简介

出版级科研作图 skill。它不是直接开始写代码，而是先确定科学结论，再确定证据层级、图型、backend、统计标注和导出约束。

它支持 Python 和 R。Python 适合 matplotlib/seaborn 风格图；R 适合 `ggplot2`、`patchwork`、`ComplexHeatmap`、`ggtree` 或更符合群体遗传学惯例的图。

### 可以帮你做什么

- 围绕一个核心结论设计图。
- 根据证据层级选择图型，而不是凭习惯画图。
- 生成 grouped bars、trend lines、scatter plots、heatmaps、多面板图、Manhattan plots、XP-EHH regional plots、FST/pi heatmaps、PCA plots、ADMIXTURE/STRUCTURE bars、带 metadata 的系统发育树等。
- 判断 Python 还是 R 更合适。
- 应用出版级字体、配色、排版、图例、矢量导出和 DPI 规则。
- 使用色盲安全配色和灰度检查。
- 根据投稿要求和常见坑检查图，并区分独立生物观测单位、嵌套/配对主键、缺失/删失与真实 0。
- 支持整篇论文共享单一 `style.json` 锁死跨图配色/符号/线型/顺序与单位，避免多图风格漂移。
- 覆盖与数据绑定的机制示意图与 Graphical Abstract 硬约束（遮图自测、相关性禁画因果箭头、实测与示意边界分离、缩略图级可读）。
- 提供可选印前预检脚本 `scripts/figure_preflight.py`：按目标印刷栏宽（mm）实算 PDF 缩放后字号/线宽、检查字体嵌入/Type 3/跨行文字重叠，并生成原图/灰度/三类色盲（Protanopia/Deuteranopia/Tritanopia）5 联审校拼图（光栅输入仅做 5 联颜色校样）。
- 内置「先盲读成品、再独立反查原表」审图闭环及可复用脚本 4 项轻量边界自测（行序无关、重复/缺失键显式报错、标题/计数动态计算、极端值与长标签不裁切）。

### 典型用法

```text
使用 scientific-figure-making 为这个结果设计一张多面板科研图。
```

```text
帮我画 PCA 图，但先帮我明确核心结论和证据层级。
```

```text
请为这个带注释的矩阵设计一个 R ComplexHeatmap 作图流程。
```

### 与类似可视化 skill 的区别

| 对比对象 | 区别 |
| --- | --- |
| 通用作图助手 | 先做 Figure Contract：结论、证据层级、图型、backend、统计和导出约束。 |
| 探索性数据分析图 | 聚焦可投稿的出版级图，而不是临时 EDA 截图。 |
| Web 可视化工具 | 明确排除 Plotly、Altair、Bokeh、dashboard 和 web-first interactive graphics。 |
| Illustrator/Figma-first 信息图流程 | 聚焦可复现、代码驱动的科研图。 |

### 参考来源

原始结构来自 [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers)，尤其是其中 `scientific-figure-making/` 目录和 reference 文件布局。后续吸收了：

| 参考来源 | 吸收的思想 |
| --- | --- |
| [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) | 起始实现、出版级作图 reference、demo 和作图模式。 |
| [`Yuan1z0825/nature-skills`](https://github.com/Yuan1z0825/nature-skills) | 参考其中 `nature-figure` 的思路：R backend、Figure Contract、`figure-contract.md`、`r-backend.md` 和群体遗传学图型。 |
| [`AcademicForge/scientific-visualization`](https://github.com/AcademicForge/scientific-visualization) | Okabe-Ito 配色、灰度检查、期刊列宽参考和 submission checklist。 |
| [`JLSteenwyk/iris`](https://github.com/JLSteenwyk/iris) | 按最终印刷栏宽反算缩放字号/线宽、灰度+三类色盲 5 联审校拼图、整篇论文共享 `style.json`、先盲读再独立反查原表、独立观测单位与复合主键校验、真正不同的多方案原型标准、可复用脚本边界自测及机制图/Graphical Abstract 硬原则。 |

评估但没有采纳：[`AcademicForge/scientific-visualization`](https://github.com/AcademicForge/scientific-visualization) 中大量内联代码片段，因为它们占用上下文但没有增加决策结构；Flexoki 配色，因为它更适合 UI/代码审美，不适合作为科学图的色盲安全配色；[`JLSteenwyk/iris`](https://github.com/JLSteenwyk/iris) 的 17 技能拆包结构、`pypubfigs`/`ggpubfigs`/`colorspacious` 强依赖、植物/标本解剖模板库及静态网页构建器，因为它们会明显增加路由开销与环境依赖。

## patent-workbench-skill

### 简介

专利工作台 Skill，适用于 Claude Desktop、Codex 等具备文件读取、联网检索和文档写入能力的 Agent。它可以把项目材料、代码、设计文档或 PPT 转成候选专利点，进一步生成结构化技术交底书草稿；在已有通知书、对比文件和原申请文件时，也可辅助拆解审查意见并草拟答复文本。

本 skill 聚焦**零环境依赖、纯 Markdown 跨 Agent 轻量工作流**，核心特色为交底阶段前置“创造性储备”、四层退守创造性论证方法论与审查意见答复辅助；若需要本地 Python 检索爬虫、申请文件四件套、向量案例库或完整 Word 自动导出等重型工具链，推荐直接使用上游 [`handsomestWei/patent-disclosure-skill`](https://github.com/handsomestWei/patent-disclosure-skill)（两者定位互补、可并存使用）。

### 可以帮你做什么

- 收集技术主题、项目材料、发明人、权利人、输出路径和脱敏要求。
- 扫描设计文档、代码、Word 文件、PPT 或用户粘贴的文字。
- 提炼候选专利点，并让用户确认、合并或拆分。
- 通过 CNIPA 公布公告和 Google Patents 做现有技术检索。
- 撰写中文技术交底书，包括背景技术、发明内容、技术方案、实施例、附图说明和权利要求雏形。
- 辅助分析补正通知书或审查意见通知书，草拟意见陈述书和权利要求修改思路。
- 需要时生成 Mermaid 系统图和流程图。
- 在工具可用时保存 `.md`，并尝试生成 `.docx`。
- 识别迭代修改意图，修订已有草稿，保存新时间戳版本，避免覆盖旧稿。

> 专利实务提醒：该 skill 只用于技术材料梳理和文本草拟辅助，不构成法律意见或专利代理意见。正式提交给国知局的文件应由申请人或专利代理师复核。

### 典型用法

```text
使用 patent-workbench-skill 从这个项目目录中挖掘专利点。
```

```text
帮我为这个算法起草一份中文技术交底书。
```

```text
请修改已有交底书的第 3 章，并补充一个实施例。
```

```text
请根据这份审查意见通知书和对比文件，帮我草拟一版意见陈述书。
```

### 与类似专利写作流程的区别

| 对比对象 | 区别 |
| --- | --- |
| 通用专利写作 prompt | 包含项目扫描、专利点挖掘、查新、交底书撰写、自检和迭代处理。 |
| 只适用于 Claude Code 的专利流程 | 已改成跨 Agent 工作流：Claude Desktop、Codex 或其他具备文件/联网/写入能力的工具均可使用；Desktop Commander 只是 Claude Desktop 的可选增强方式。 |
| 手工交底书模板 | 在撰写前先分析技术问题、技术效果、现有技术区别和权利要求雏形。 |
| 重型上游工具包（如 [`handsomestWei/patent-disclosure-skill`](https://github.com/handsomestWei/patent-disclosure-skill)） | 上游提供 10 模块全链路与本地 Python/Playwright/向量库/Word 脚本；本 skill 坚持零环境依赖、纯文本开箱即用，并突出交底阶段创造性储备、四层退守论证与 OA 答复草拟方法论。 |

### 参考来源

这个 skill 有一个明确来源：[`handsomestWei/patent-disclosure-skill`](https://github.com/handsomestWei/patent-disclosure-skill)。当前版本把原本面向 Claude Code 的工作流改造成跨 Agent 的专利工作台 Skill，并扩展了审查意见答复辅助草拟模式。

| 原 Claude Code 版本 | 桌面适配版本 |
| --- | --- |
| 使用 `cnipa_epub_search.py` 和 Playwright | 使用内置 web search 检索 CNIPA 和 Google Patents。 |
| Claude Code `Read` / `Write` / `Bash` | Desktop Commander 风格的文件读写和 shell 降级。 |
| Python Office 转换脚本 | 优先 Word MCP，其次本地脚本，最终降级为 Markdown-only。 |
| 通过命令行工具渲染 Mermaid | 默认输出 Mermaid code block，可选 `npx mmdc` 渲染。 |
| helper script 记录迭代日志 | 桌面环境友好的手工追加/更新流程。 |

没有混入其他外部 skill 仓库。

## 安装

### 方式一：安装整个仓库

克隆仓库，然后把需要的 skill 目录复制到你的 agent runtime 使用的 skill 文件夹。

```bash
git clone https://github.com/guoyingwei6/scientific-research-skills.git
```

复制一个或多个 skill：

```bash
cp -R scientific-research-skills/literature-mentor ~/.codex/skills/
cp -R scientific-research-skills/scientific-paper-writing ~/.codex/skills/
cp -R scientific-research-skills/scientific-figure-making ~/.codex/skills/
cp -R scientific-research-skills/patent-workbench-skill ~/.codex/skills/
```

请把 `~/.codex/skills/` 替换成你所用 agent 的实际目录。

常见位置：

| Runtime | 常见 skill 目录 |
| --- | --- |
| Codex | `~/.codex/skills/` |
| Claude Code | `~/.claude/skills/` |
| Claude Desktop | Project Knowledge 或 user skill directory，取决于你的设置 |
| Gemini | `~/.gemini/skills/` |

安装后重启 agent。

### 方式二：只安装单个 skill

如果你的 agent 支持从 GitHub 子目录安装，可以只安装需要的目录，例如：

```text
https://github.com/guoyingwei6/scientific-research-skills/tree/main/scientific-paper-writing
```

## 让 agent 帮你安装

你也可以把下面的指令发给具备终端或文件访问权限的 agent：

```text
请从下面这个仓库安装 scientific-paper-writing skill：
https://github.com/guoyingwei6/scientific-research-skills

把 scientific-paper-writing 目录复制到你的本地 skills 目录。重启后请验证这个 skill 是否已经可用。
```

```text
请从下面这个仓库安装全部 skills：
https://github.com/guoyingwei6/scientific-research-skills

把 literature-mentor、scientific-paper-writing、scientific-figure-making 和 patent-workbench-skill 复制到当前 agent 的 skills 目录。不要复制无关文件。安装完成后请验证这些 skills 是否可用。
```

Claude Desktop 可以这样说：

```text
请把这个仓库里的 skill 文件夹作为 Project Knowledge 使用：
https://github.com/guoyingwei6/scientific-research-skills

只安装或导入我需要的 skill 目录，并把每个目录里的 SKILL.md 作为入口文件。
```
