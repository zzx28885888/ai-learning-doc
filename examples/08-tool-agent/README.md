# 实验 8：一个能查天气、算数、写文件的 Agent

## 它说保存了，拿什么证明？

在本目录依次运行 `python replay.py approve`、`python replay.py false-report`、`python replay.py revise`。先猜三个场景结束时临时文件的内容，再看终端核对结果。

预期依次是 1440 元、不存在、1440 元。最后一次只批准了第一笔，改为 1500 元时被拒绝。临时目录退出后会清理，验收看回放内的核对结果。

回放之后可做[框架对照](../../AI入门到实战-独立开发者版.md#framework-lab)。按附录安装选修依赖后，在本目录执行 `python typed_budget.py` 与 `python budget_graph.py`。两者都不访问模型。真实模型对照由实验 00 单独提供。

目标：理解 Agent 的核心循环——模型输出动作、程序执行工具、结果回喂模型、直到给出最终答案。

## 先做离线回放

从仓库根目录运行 `python examples/08-tool-agent/replay.py`，默认依次回放六个场景。可在命令末尾指定 approve、decline、false-report、revise、retry 或 limit，只运行其中一个。需要 Python 3.10 及以上，无需安装依赖。脚本用预设动作替代模型应答，在独立临时目录内核对文件，结束后自动清理。回放固定最多四步，不使用下方的模型服务和输出目录。

先比较 decline 与 false-report，再比较 approve 与 revise。请把用户决定、工具结果、文件内容和最终答复分栏记录。false-report 成功复现错误声明时脚本正常退出，不能把它算成助手准确作答。详见[实验解析](../../AI入门到实战-独立开发者版.md#agent-replay)。

## 1. 准备

```bash
cd examples/08-tool-agent
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## 2. 运行

```bash
python agent.py
```

自定义任务：

```bash
python agent.py "帮我算一下 120*3*4，然后把结果写到 note.txt"
```

写文件时终端会停下来问 `确认？(y/N)`，输入 `y` 才会写入 `output/`。

## 3. 预期过程

```text
[step 1] {"thought":"先查杭州明天天气","tool":"get_weather","args":{"city":"杭州","date":"明天"}}
[step 2] {"thought":"明天下雨，算 4 人 3 天预算","tool":"calculate","args":{"expression":"120*3*4"}}
[step 3] {"thought":"信息够了","final":"杭州明天小雨，不建议户外活动。4 人 3 天室内活动预算为 1440 元。"}
```

模型不一定严格按这个顺序，但结构应该是“工具调用 → 结果 → 最终答案”。

## 4. 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 地址 |
| `CHAT_MODEL` | `qwen3:8b` | 对话模型 |
| `MAX_STEPS` | `6` | 最大循环步数 |
| `AGENT_OUTPUT_DIR` | `output` | `write_file` 允许写入的目录 |

## 5. 这个实验真正教什么

- Agent = 模型 + 工具 + 循环 + 停止条件。
- 工具结果必须回喂模型，否则它不知道执行成功没有。
- 有副作用的工具必须人工确认。
- `calculate` 用 AST 白名单，不用 `eval`；`write_file` 限制在 `output/` 内。
- 最大步数是必须的，否则工具报错时可能无限重试。

## 6. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 模型输出不是 JSON | 小模型不稳定 | 换大一点的模型，或把温度保持 0 |
| 一直调同一个工具 | 工具返回没有帮助 | 在工具结果里明确写错误原因 |
| 写文件被拒绝 | 路径不在 `output/` | 这是有意限制，改 `AGENT_OUTPUT_DIR` 或换路径 |
| 到 6 步还没答案 | 任务太复杂 | 拆小任务，或调大 `MAX_STEPS` |

## 7. 扩展

1. 把 `get_weather` 换成真实天气 API。
2. 加 `search_docs`，变成 RAG Agent。
3. 把 `MAX_STEPS` 改成 2，观察失败方式。
4. 故意让工具返回错误，看它会不会重试到死。
5. 加删除文件工具，强制二次确认。
