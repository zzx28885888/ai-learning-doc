# 实验 5：会议纪要转 JSON

## 谁答应了这件事？

在本目录用 `python meeting_json.py -t "小林负责整理发票。"`，再把文本改成“整理发票。”。对照 items 内的 owner 和 due。第一次应保留小林，第二次负责人应为“未指定”，两次均没有日期。

若模型填了明天，字符串类型仍然正确。把它记为事实错误。若 priority 不在 high、medium、low 中，则是格式约束失败。两种问题需要不同的修法。

目标：把一段自然语言会议记录转成结构化待办，并用 JSON Schema 校验、失败重试。

## 1. 准备

```bash
cd examples/05-meeting-json
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

确认 Ollama 有可用的对话模型：

```bash
ollama list
```

默认用 `qwen3:8b`。你本地如果只有别的模型：

```powershell
$env:CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

```bash
export CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

## 2. 运行

用内置示例：

```bash
python meeting_json.py
```

读文件：

```bash
python meeting_json.py -f notes.txt
```

直接传文本：

```bash
python meeting_json.py -t "小王下周三前交合同，很急。小李周五前确认预算。"
```

## 3. 预期输出

```json
{
  "items": [
    {
      "owner": "小王",
      "task": "把合同发给客户",
      "due": "下周三前",
      "priority": "high"
    },
    {
      "owner": "小李",
      "task": "跟进预算",
      "due": "周五前",
      "priority": "medium"
    }
  ]
}
```

字段值会因模型不同而变化，但结构应该稳定。

## 4. 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 地址 |
| `CHAT_MODEL` | `qwen3:8b` | 对话模型 |
| `MAX_RETRIES` | `1` | Schema 校验失败后的重试次数 |

## 5. 这个实验真正教什么

- “请只输出 JSON”不是保证，必须校验。
- 校验失败时，把错误信息回喂给模型，比重新发一遍原始提示更有效。
- 小模型也能稳定做结构化抽取，前提是 Schema 小、规则明确、温度低。

## 6. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 输出带 Markdown 代码块 | 模型没遵守“只输出 JSON” | 代码会剥掉代码块，属于正常兜底 |
| 字段缺失 | 模型偷懒 | 校验会报错并重试，可把 `MAX_RETRIES` 调到 2 |
| `priority` 不在枚举里 | 模型自造值 | 校验会拦住；规则里已限定 high/medium/low |
| 连接失败 | Ollama 没启动 | `ollama serve` |
