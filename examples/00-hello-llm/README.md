# 实验 0：把本地模型跑通

## 同一条消息，哪一层先出了错？

先用一种语言跑通，记下服务地址、模型标签和响应。再用另一种语言发同样的问题。若只有一边失败，优先比较进程读到的配置和请求格式。

两段中文不必逐字相同。能指出哪一次请求到达服务、哪一次收到了有效正文，就能把环境问题和回答质量分开。

目标：用 Python 和 Java 各调用一次本地 Ollama，确认环境可用。

具体文字不重要，重要的是：**请求发出去了，模型回话了。**

## 已经有本地模型时

[环境课](../../AI入门到实战-独立开发者版.md#local-ai)提供 Strata、Ollama 和 Docker 三条路线。在本目录运行 `python python/local_chat.py strata` 或 `python python/local_chat.py ollama`，只用 Python 标准库，不自动拉取模型。题目要求按每晚 600 元计算两晚上限，预期 1200 元。原有 Python 和 Java 示例仍使用 Ollama。

| 本机进程环境变量 | 默认值 | 用途 |
| --- | --- | --- |
| `STRATA_BASE_URL` | 无，Strata 路线必填 | 当前实例公布的本机 HTTP 或 HTTPS 兼容地址，含 /v1 |
| `STRATA_MODEL` | 无，Strata 路线必填 | 非空服务模型 ID，Qwen4 模型包名不一定等于 ID |
| `STRATA_API_KEY` | 空 | 仅兼容服务要求 Bearer 认证时通过私有环境传入 |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama 原生地址，不附加 /v1 |
| `CHAT_MODEL` | `qwen3:8b` | 已安装的 Ollama 对话模型完整标签 |

两种地址均限本机回环，禁止在 URL 中附带凭据。脚本只读本次进程环境，改后重新运行即可，无后台、无配置文件加载、无需部署。下方步骤仅针对原有 Ollama 练习。

## 1. 确认 Ollama

```bash
ollama list
```

仅在缺少模型且确认需要时下载。权重可能占用数 GB，先核对模型页大小和 Ollama 存储目录。

```bash
ollama pull qwen3:8b
```

也可以直接用你本地已有的模型。PowerShell：

```powershell
$env:CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

macOS / Linux：

```bash
export CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

## 2. Python 版

```bash
cd python
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate
pip install -r requirements.txt
python hello_llm.py
```

可选环境变量：

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 地址 |
| `CHAT_MODEL` | `qwen3:8b` | 对话模型 tag |

## 3. Java 版

需要 Java 17+（文本块 + `HttpClient`）。

```bash
cd java
javac HelloLlm.java
java HelloLlm
```

同样支持 `OLLAMA_BASE_URL` 和 `CHAT_MODEL` 环境变量。

## 4. 预期输出

一段三句话左右的解释。具体文字会因模型和版本不同而变化。

## 5. 如果失败

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 连接被拒绝 | Ollama 没启动 | 运行 `ollama serve` |
| 404 / model not found | 模型名不对 | `ollama list` 看准确名称，设置 `CHAT_MODEL` |
| 超时 | 模型太大或首次加载慢 | 换小模型，或把超时调大 |
| 中文乱码 | 终端编码问题 | 改用 UTF-8 终端，或先写入文件 |
