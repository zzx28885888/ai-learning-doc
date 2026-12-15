# 变更记录

## 1.2 — 2026-12-15

- 逐章学习任务与 DocQA 项目练习、74 道自测解析、11 个离线互动演示、AI 辅助编程工作坊，修订实验 07 与 10。

## 1.1 — 2026-12-03

- 增加作者署名：mch。
- 增加版权与许可说明：文字 CC BY-NC-SA 4.0，代码 MIT。
- 清理 MCP 示例中的本地绝对路径，改用通用占位路径。
- 移除 README 中的内部仓库说明。
- 校订读者与定位表述：示例以 Python 为主，Java 提供接入补充；目标调整为“做出可上线的 MVP”。
- HTML 阅读版增加作者、版本、版权页脚与侧边栏信息。
- 构建脚本改为相对路径，新增 `npm run build/lint/check/serve`。
- 新增 `examples/00-hello-llm`（Python + Java），支持 `CHAT_MODEL` / `OLLAMA_BASE_URL` 环境变量。
- 新增 `examples/05-meeting-json`、`06-local-rag`、`08-tool-agent`、`09-mcp-notes`，均在本机实测。
- 新增 `examples/01-three-prompts`、`02-first-classifier`、`03-tiny-network`、`04-token-temperature-cost`、`11-product-teardown`、`12-prd-unit-economics`。
- 新增 `examples/10-rag-eval`：20 条评测集 + Hit@4/拒答脚本，基线 Hit@4 = 0.88。
- `03-tiny-network` 提供 sklearn 版，避免为了看决策边界安装 PyTorch。
- 新增 `capstone/`：文档问答 MVP，含 API Key 鉴权、上传、RAG、额度、7 个测试、Dockerfile。
- 新增 `site/`：需求验证落地页，含免费/付费对比、FAQ、GitHub 入口和部署说明；未开售、不收款。
- 发布到 GitHub：https://github.com/zzx28885888/ai-learning-doc
- 根 `index.html` 改为跳转落地页，免费正文仍可直接打开。
- 拆分公开免费层与私有付费交付仓库；公开仓库不再展开定价、渠道和运营细节。
- 修正 Java 版本说明：文本块需要 Java 17+，不是 Java 11+。
- 修正 MCP 代码：兼容 `mcp` 2.x 的 `MCPServer` 改名。
- 新增 `LICENSE`、`LICENSE-CODE`、`PUBLISHING.md`、`CHANGELOG.md`。

## 1.0 — 2026-12

- 初版：14 章 + 6 个附录，13 个实验。
- 覆盖 AI 基础、训练、神经网络、LLM、提示、RAG、多模态、Agent、MCP、工程化、AI SaaS 与 90 天路线。
