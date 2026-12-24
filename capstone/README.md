# DocQA capstone

## 一份制度，两个账户，三道题

用虚构账户甲上传[费用报销政策](../examples/06-local-rag/docs/expense_policy.md)，乙保持空白。甲先问“北京每晚上限多少”，再问“北京两晚，每晚 650 元，一定能报多少”。乙只问第一题。每次保留状态、来源和可核对的原句。

甲应能找到每晚 600 元的依据，并区分两晚上限 1200 元与实际支付。乙没有文档，应走缺资料分支，不能出现甲的引用。若页面只显示提示，到下方 API 示例核对状态。用测试替身通过接口检查，仍需另行核验真实回答。

有 PDF、Word、Excel 或 PPTX 练习附件时，先按[文档导入练习](../AI入门到实战-独立开发者版.md#framework-lab)在本地转换，核对来源和数字后再上传生成的 Markdown。服务端仍只接受 TXT 和 Markdown，无需给应用镜像安装解析库。

一个能真正跑起来的“文档问答 MVP”骨架，用来把书里的 RAG、提示、API、鉴权、额度、部署串成一条线。

它不是成品 SaaS。它的价值是：**你拿到手就能跑、能改、能上线，并且知道还缺什么。**

## 能做什么

- 邮箱换取 API Key（key 只显示一次，数据库只存 SHA-256）
- 上传 Markdown / TXT，自动切块、embedding、入库
- 基于自己的资料回答问题，返回引用来源和相似度
- 免费额度：默认 50 次，用完返回 `402`，方便接支付
- 使用量记录：`/v1/me` 可查
- 自带单页 UI，无需前端构建
- 无 Ollama 时可开 `FAKE_LLM=1` 跑通完整流程
- 有测试、Dockerfile、环境变量样例

## 目录

```text
capstone/
├── app/
│   ├── main.py       # FastAPI 路由
│   ├── db.py         # SQLite schema 与查询
│   ├── rag.py        # 切块、embedding、检索、生成
│   ├── security.py   # API Key 生成/哈希/校验
│   └── config.py     # 环境变量
├── web/index.html    # 单页 UI
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── requirements.txt
├── Dockerfile
└── .env.example
```

## 1. 本地跑

```bash
cd capstone
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8081
```

打开 http://127.0.0.1:8081 。

先确认 Ollama 有模型：

```bash
ollama list
ollama pull nomic-embed-text
```

如果本地模型名不一样：

```powershell
$env:CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

## 2. 用 API 跑一遍

创建账号：

```bash
curl -X POST http://127.0.0.1:8081/v1/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com"}'
```

返回里的 `api_key` 只显示一次。设到 shell：

```bash
export DOCQA_KEY="dq_..."
```

上传：

```bash
curl -X POST http://127.0.0.1:8081/v1/documents \
  -H "Authorization: Bearer $DOCQA_KEY" \
  -F "file=@../examples/06-local-rag/docs/expense_policy.md"
```

提问：

```bash
curl -X POST http://127.0.0.1:8081/v1/ask \
  -H "Authorization: Bearer $DOCQA_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"一线城市住宿费上限是多少？","k":3}'
```

## 3. 测试

测试用假模型，不需要 Ollama：

```bash
cd capstone
pytest -q
```

覆盖：

- 健康检查与首页
- 注册、重复邮箱、`/v1/me`
- 未带 key / 错 key 的 401
- 上传、列表、提问、引用来源
- 没有文档时的 409
- 免费用完后的 402
- 不支持的文件类型 415

## 4. 没有 Ollama 时

```powershell
$env:FAKE_LLM="1"
uvicorn app.main:app --reload --port 8081
```

```bash
export FAKE_LLM=1
uvicorn app.main:app --reload --port 8081
```

假模型只用于跑通流程，回答固定，embedding 是哈希向量，不具备真实语义检索能力。

## 5. Docker

从本目录执行。若要先练习网页和上传，按[环境课的 Docker 模拟路线](../AI入门到实战-独立开发者版.md#local-ai)运行，不需要模型。以下为真实 Ollama 路线，须先确认宿主机已有两种模型。镜像缺失或代码变化时运行 `docker build -t docqa .`，可能下载基础镜像和依赖。

~~~bash
docker run --rm --pull=never -p 127.0.0.1:8082:8000 -v docqa-real-data:/data --add-host=host.docker.internal:host-gateway -e OLLAMA_BASE_URL=http://host.docker.internal:11434 -e CHAT_MODEL=qwen3:8b -e EMBED_MODEL=nomic-embed-text docqa
~~~

两个标签换成实际已安装值。访问 http://127.0.0.1:8082/ 。[Docker Desktop 的宿主机地址](https://docs.docker.com/desktop/features/networking/networking-how-tos/)与容器内 localhost 不同。若服务只允许本机回环且容器不可达，优先用宿主机 Python 启动应用，勿直接暴露模型端口。此项目使用 Ollama 原生聊天和嵌入路径，仅修改地址无法切换为 Strata 兼容接口。模拟与真实向量分卷保存。

## 6. 环境变量

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DB_PATH` | `data/docqa.db` | SQLite 路径 |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 地址 |
| `CHAT_MODEL` | `qwen3:8b` | 回答模型 |
| `EMBED_MODEL` | `nomic-embed-text` | embedding 模型 |
| `FREE_QUERIES` | `50` | 免费提问次数 |
| `MAX_UPLOAD_BYTES` | `1048576` | 单文件上限 |
| `FAKE_LLM` | `0` | `1` 时使用假模型 |
| `ALLOW_SIGNUP` | `1` | 设为 `0` 时关闭注册，已签发的 API Key 仍可用。重启进程后生效。 |

### 对外试用 / External pilot

- 在仅本机可访问时预先创建试用账户，随后以 `ALLOW_SIGNUP=0` 重启。通过 HTTPS 反向代理提供访问，在代理限制请求体大小、上传和提问频率。真实模型与向量服务保持私有；试用先使用虚构文档。
- Provision pilot accounts while the service is loopback-only, then restart with `ALLOW_SIGNUP=0`. Use an HTTPS reverse proxy with request size and upload/query rate limits. Keep model and embedding services private and use synthetic documents for the pilot.
- 正常模型失败会退回预留额度。进程被强制终止时，`usage_log` 可能留下 `ask_pending`，试用前需约定停机后核对和退回的流程。
- Model failures release the reserved quota. Forced termination can leave `ask_pending` records in `usage_log`. Define how to reconcile and refund those reservations with workers stopped before opening the pilot.

## 7. 上线前必须补的

这个骨架故意留了缺口，别直接收钱上线：

| 缺口 | 为什么重要 | 建议 |
| --- | --- | --- |
| 邮箱验证 | 现在任何人用任意邮箱就能注册 | 加验证码或 magic link |
| 限流 | 免费额度防不住并发刷接口 | 按 IP / key 做速率限制 |
| 支付 | 402 只是返回错误，没有收款 | 接 Stripe / 小报童 / 面包多的订单回调 |
| 套餐 | `plan` 只有 free | 加 `pro`、额度、到期时间 |
| 数据隔离 | 已按 `user_id` 过滤，但没有审计 | 加租户测试和越权测试 |
| 向量规模 | 全量加载进内存，适合小数据 | 超过几万块换 pgvector / Qdrant |
| 后台任务 | 上传时同步 embedding，大文件会超时 | 加队列（RQ / Celery / arq） |
| 可观测性 | 只有 `/healthz` | 加结构化日志、错误追踪、延迟指标 |
| 备份 | SQLite 单文件 | 定时备份 + 恢复演练 |
| 合规 | 用户文档可能含隐私 | 写清隐私政策、删除机制、数据保留期 |

## 8. 建议的改造顺序

1. 换成 Postgres + pgvector，把 `db.py` 的查询层替换掉。
2. 上传改为异步任务，前端轮询状态。
3. 加支付回调，`plan` 从 free 升到 pro。
4. 加限流和审计日志。
5. 加“删除我的数据”接口。
6. 用真实用户文档跑 20 条评测，再谈效果。

## 9. 许可

代码 MIT，见仓库根目录 `LICENSE-CODE`。示例文档仅用于演示。
