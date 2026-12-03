# 实验 6：50 行做一个本地知识库

目标：不依赖向量数据库，用 NumPy + Ollama embedding 手写一个最小 RAG，把“切块 → 向量化 → 检索 → 拼上下文 → 回答”每一步都摊开。

## 1. 准备

```bash
cd examples/06-local-rag
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
ollama pull nomic-embed-text
```

`docs/` 里已经放了三篇示例文档：员工手册、报销政策、IT 运维规范。你可以直接替换成自己的 Markdown / txt。

## 2. 运行

问一个问题后退出：

```bash
python rag.py -q "一线城市住宿费上限是多少？"
```

交互模式：

```bash
python rag.py
```

指定文档目录和检索条数：

```bash
python rag.py -q "服务器迁移窗口是什么时候？" --docs docs --k 3
```

## 3. 预期输出

```text
共 3 个块，embedding 模型：nomic-embed-text

--- 检索到的来源 ---
0.812  expense_policy.md  一线城市（北京、上海、广州、深圳）住宿费上限为 600 元/晚。...
0.771  employee_handbook.md  一线城市：每晚不超过 600 元。...

--- 回答 ---
一线城市住宿费上限为 600 元/晚。[1][2]
```

分数和排序会因模型、文档和切块方式变化。

## 4. 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 地址 |
| `EMBED_MODEL` | `nomic-embed-text` | embedding 模型 |
| `CHAT_MODEL` | `qwen3:8b` | 回答模型 |
| `DOCS_DIR` | `docs` | 文档目录 |
| `TOP_K` | `4` | 默认检索条数 |
| `CHUNK_SIZE` | `500` | 切块大小（字符） |
| `CHUNK_OVERLAP` | `80` | 块间重叠（字符） |

## 5. 中文场景的注意点

`nomic-embed-text` 主要面向英文，中文检索不一定好。做中文 RAG 时优先换：

- `bge-m3`
- `qwen3-embedding`（如果你本地有这个 tag）

```bash
ollama pull bge-m3
```

```powershell
$env:EMBED_MODEL="bge-m3"
```

换模型后**必须重新建索引**，因为向量维度不同，脚本每次启动都会重算，不会混用旧向量。

## 6. 这个实验真正教什么

- RAG 的核心不是向量库，而是“切块 + 召回 + 上下文”。
- 检索质量差，后面换再大的模型也救不回来。
- 先用手写版本建立直觉，再上 LlamaIndex / LangChain / 向量库。

## 7. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `embedding 返回为空` | 模型名不对或模型不支持 embedding | `ollama list` 确认 tag |
| 404 | 用了旧版 `/api/embeddings` 且模型不兼容 | 代码已优先 `/api/embed` 并自动回退 |
| 回答“资料中未找到” | 检索没召回 | 调大 `--k`，调小 `CHUNK_SIZE`，或换 embedding 模型 |
| 中文效果差 | `nomic-embed-text` 不擅长中文 | 换 `bge-m3` |
| 第一次很慢 | 模型首次加载 | 正常，后续会快 |
