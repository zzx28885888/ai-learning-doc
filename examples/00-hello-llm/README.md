# 实验 0：把本地模型跑通

目标：用 Python 和 Java 各调用一次本地 Ollama，确认环境可用。

具体文字不重要，重要的是：**请求发出去了，模型回话了。**

## 1. 确认 Ollama

```bash
ollama list
```

如果还没有模型：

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
