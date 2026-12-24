# AI 入门到实战 · 独立开发者版

[![CI](https://github.com/zzx28885888/ai-learning-doc/actions/workflows/ci.yml/badge.svg)](https://github.com/zzx28885888/ai-learning-doc/actions/workflows/ci.yml)
[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/text-CC%20BY--NC--SA%204.0-lightgrey.svg)](LICENSE)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE-CODE)

面向有编程基础的 Python 和 Java 开发者，帮助读者做出自己的 AI 应用。公开实验以 Python 为主，部分章节有 Java 示例。

A practical guide for Python and Java developers with programming experience. The public labs primarily use Python, with Java examples in selected chapters.

- 作者：mch
- 版本：1.3
- 资料截止：2026-12
- 结构：14 章（第 0–13 章）+ 6 个附录
- 主线：AI → 训练 → 神经网络 → LLM → 提示 → RAG → 多模态 → Agent → MCP → 工程化 → SaaS → 路线图

- GitHub：https://github.com/zzx28885888/ai-learning-doc
- 在线阅读：https://zzx28885888.github.io/ai-learning-doc/

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `AI入门到实战-独立开发者版.md` | 主文档，可编辑的 Markdown 源文件 |
| `AI入门到实战-独立开发者版.html` | 阅读版，自带目录、搜索、深色模式、打印样式 |
| `index.html` | 打开后自动跳到落地页 |
| `LICENSE` | 文字部分许可：CC BY-NC-SA 4.0 |
| `LICENSE-CODE` | 代码部分许可：MIT |
| `PUBLISHING.md` | 公开版发布说明；详细运营与付费内容在私有仓库 |
| `CHANGELOG.md` | 版本变更记录 |
| `examples/` | 13 个实验目录（00–12）均已整理；其中 07 依赖较重 |
| `capstone/` | 可运行的文档问答 MVP：API Key、上传、RAG、额度、测试、Docker |
| `site/` | 落地页与购买页，销售状态和价格由 `site/config.js` 控制 |
| `.build/` | 构建目录，含 Markdown → HTML 脚本与依赖，可忽略 |

## 快速开始

### 阅读

双击 `AI入门到实战-独立开发者版.html`。

双击 `index.html` 会打开需求验证落地页；点“免费开始读”再进入正文。

阅读版特性：

- 左侧章节目录，滚动时高亮当前章节
- 顶部搜索框，按 `/` 聚焦，支持章节/概念/代码搜索
- 深色 / 浅色模式
- 代码块一键复制
- 打印 / 导出 PDF
- 手机端自适应

### 编辑

用 VS Code、Typora、Obsidian 或任意 Markdown 编辑器打开：

```text
AI入门到实战-独立开发者版.md
```

改完后，在项目根目录重新生成 HTML：

```bash
node .build/build.js
```

构建依赖是 `.build/node_modules/markdown-it`。如果依赖丢失：

```bash
cd .build
npm install markdown-it@14.1.0
```

Windows PowerShell 下如果 `npm` 不可用，改用 `npm.cmd`。

构建脚本也提供了 npm 命令：

```bash
cd .build
npm run build
npm run lint
npm run check
npm run serve
```

### 导出 PDF

打开 HTML → 点击左下角“打印 / PDF” → 目标选择“另存为 PDF”。

打印样式已经做了适配：隐藏侧边栏、保留代码块和表格、避免跨页断裂。

### 导出 Word

用 Word 打开 HTML，另存为 `.docx`。排版会有一些变化，适合交付/批注；如果要长期编辑，建议保留 Markdown 源文件。

## 阅读建议

打开 HTML 阅读版，在章节开头选择“直接练习”。可离线操作 11 个演示，展开自测核对答案。做作品时按第 6、10、13 章记录证据、评测和复现步骤。运行实验需下载对应文件和依赖。

| 目标 | 读法 |
| --- | --- |
| 快速建立判断 | 第 1–4 章 + 第 11 章 |
| 完整实战 | 全书 + 13 个实验 |
| 直接做作品 | 第 4–6 章、第 8–10 章、第 12–13 章 |

新增[框架实战课](AI入门到实战-独立开发者版.md#framework-lab)，用一张差旅单练习附件转换、上下文选择、Pydantic AI 和 LangGraph。主线不需要模型。

没有模型也能从[离线检索实验](AI入门到实战-独立开发者版.md#offline-lab)开始。用 Python 标准库对比两轮检索，核对一次错误报价和一次合理拒答。接着做[Agent 离线回放](AI入门到实战-独立开发者版.md#agent-replay)，核对六种工具执行结果。需要本地模型的实验另有环境说明。

## 免费正文与实战交付包

本书正文是**免费正文**，完整 14 章 + 6 附录，不删章；文字采用 CC BY-NC-SA 4.0，代码采用 MIT。

三档都包含同一本完整正文，区别在交付物：

| 档位 | 内容 | 价格入口 |
| --- | --- | --- |
| 免费正文 | 完整正文、13 个实验目录、基础 DocQA capstone、20 条 RAG 评测基线 | ¥0 |
| 实战交付包 | 版本化交付包、扩展评测（50–100 条）、生产级 capstone、部署清单、12 个月更新、集中答疑 | 落地页 |
| 专业版 | 实战交付包 + Java 并行线 + 1 次代码 / 架构 review + 优先答疑 | 落地页 |

付费内容不放在这个公开仓库，也不重复卖已经公开的 MIT 代码；它按商业许可独立提供。免费版不会收回。具体边界见 `PUBLISHING.md`。

## 版权与许可

- 作者：mch
- 版权：© 2026 mch
- 文字：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- 代码：MIT
- 付费内容（实战交付包 / 专业版）：按购买时的商业许可执行

转载、改编本书文字请保留作者署名和出处，并以相同许可共享；不得直接用于商业销售或商业培训。代码可用于商业项目，但需保留版权声明。

## 反馈与勘误

请在项目仓库提交 Issue；如果你是在其他平台看到本书，也欢迎在对应页面留言。

## 说明

- 代码以“最小可跑、概念正确”为目标，不追求生产级完整。
- 模型、框架、协议版本变化很快，使用前请按附录 E 的清单核对官方文档。
- 书中涉及的合规内容不构成法律意见。
- 本书为独立项目；示例代码与文档分开授权。

## 版本记录

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| 1.0 | 2026-12 | 初版：14 章 + 6 个附录，13 个实验 |
| 1.3 | 2026-12-21 | 完善教材、自测和实验自查，校准盈亏平衡计算与离线评测说明。 / Refined lessons, self-checks, break-even calculations, and offline evaluation guidance. |
| 1.2 | 2026-12-15 | 逐章学习任务与 DocQA 项目练习、74 道自测解析、11 个离线互动演示、AI 辅助编程工作坊，修订实验 07 与 10。 |
| 1.1 | 2026-12-03 | 发布准备：补充作者署名、版权与许可；清理示例路径与内部说明；校订读者与定位表述 |
