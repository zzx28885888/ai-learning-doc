# 实验 6：搭建一个本地知识库

## 找到了上限，还缺哪句？

在本目录运行 `python rag.py -q "北京住两晚，每晚650元，能确定拿到多少钱？" --k 1`，再只把 k 改为 4。对照 docs/expense_policy.md 的住宿标准与支付方式，逐次记录实际返回的来源和答案。

费用 1300 元，两晚上限 1200 元，实际个人收款未知。若同一块已经含两条规定，加大 k 未必有帮助。若命中了文件却看不清条款，打开源文件核对，不能仅凭文件名给满分。

无需模型的路线见[差旅单实战](../../AI入门到实战-独立开发者版.md#framework-lab)。先用 `python context_lab.py` 观察追问、预算和权限，再按需安装 `requirements-docs.txt`，用 `python prepare_docs.py travel.xlsx` 核对附件。命令从本目录运行。

目标：不依赖向量数据库，用 NumPy + Ollama embedding 手写一个最小 RAG，把“切块 → 向量化 → 检索 → 拼上下文 → 回答”每一步都摊开。

### 选修：核对扫描件的阅读顺序

在独立环境准备 Docling 后，执行 `python prepare_docs.py travel.pdf --docling`。首次安装和转换可能下载解析依赖、版面与表格权重，保存在虚拟环境和模型缓存中。普通文本和表格练习可跳过这一步。

2026-12-15 用 Docling 2.159.0、RapidOCR 3.10.1 和 CPU 测了两页自制 PDF。第一页放正文「Travel policy 120 CNY per day」和两列表格「Taxi / 450」，第二页只放一张写着「Travel budget 1440 CNY」的图片。生成的 Markdown 包含 120、450 和 1440。请同时核对金额对应的项目、单位和词序。数字齐全仍可能发生词序错误，未核对前不要把结果当作报销依据。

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

检索不理想时先检查预期文档是否已加载、关键句是否被切开。再固定题集与切块，选择已准备好的模型重新编码并对比，例如：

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
| 中文效果差 | 文档、切块或模型不匹配 | 按实验 10 逐项对照 |
| 第一次很慢 | 模型首次加载 | 正常，后续会快 |
