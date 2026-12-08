# 实验 7：用 YOLO 识别一张图

目标：用 ultralytics 预训练模型（yolov8n）跑一次物体检测，CPU fallback，不依赖 GPU。理解"模型 → 推理 → 结果"的最小闭环。

## 1. 准备

```bash
cd examples/07-yolo-detect
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

依赖较重：ultralytics + PyTorch + torchvision。首次安装约 200–400 MB。

## 2. 运行

默认用内置示例图（自动下载一张公共测试图）：

```bash
python yolo.py
```

指定自己的图片：

```bash
python yolo.py -i "your_image.jpg"
```

指定模型（默认 yolov8n，可换 yolov8s / yolov8m）：

```bash
python yolo.py -m "yolov8s.pt"
```

指定设备（默认 cpu，可换 cuda 如果本地有 GPU）：

```bash
python yolo.py -d "cuda"
```

## 3. 预期输出

```text
加载模型：yolov8n.pt，设备：cpu
推理图片：sample.jpg

检测结果：
  person  置信度 0.87  框 [x1, y1, x2, y2]
  car     置信度 0.91  框 [x1, y1, x2, y2]
  ...
```

置信度和框坐标会因图片、模型和设备变化。

## 4. 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `YOLO_MODEL` | `yolov8n.pt` | 模型权重文件 |
| `YOLO_DEVICE` | `cpu` | 推理设备 |
| `CONF_THRESHOLD` | `0.5` | 置信度阈值 |

## 5. 这个实验真正教什么

- YOLO = 预训练权重 + 推理循环 + 结果解析。
- 不需要训练，直接用预训练模型跑推理即可理解检测流程。
- CPU fallback 证明：没有 GPU 也能跑，只是慢一点。
- 置信度阈值是必须的，否则低置信度结果会混进来。

## 6. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 安装很慢 | PyTorch + ultralytics 首次下载 | 正常，后续会快 |
| 找不到模型 | `yolov8n.pt` 未下载 | ultralytics 会自动下载，或手动指定路径 |
| 推理很慢 | CPU 设备 | 正常；有 GPU 时换 `cuda` |
| 结果为空 | 图片太小或置信度阈值太高 | 调低 `CONF_THRESHOLD`，或换 larger 图片 |
| 内存不够 | 模型太大 | 换 `yolov8n.pt`（nano）而非 `yolov8m.pt` |

## 7. 扩展

1. 换 `yolov8s.pt` 或 `yolov8m.pt`，观察精度和速度变化。
2. 批量推理多张图片，观察结果差异。
3. 把置信度阈值调到 0.8，观察过滤效果。
4. 用自己的图片替换 sample.jpg，观察检测差异。