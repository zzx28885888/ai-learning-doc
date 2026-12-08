"""实验 7：YOLO 物体检测最小可跑版。

用 ultralytics 预训练模型 + CPU fallback，不依赖 GPU。
"""

import argparse
import os
import sys

try:
    from ultralytics import YOLO
except ImportError:
    print("需要安装 ultralytics：pip install ultralytics")
    sys.exit(1)

# 默认配置
YOLO_MODEL = os.environ.get("YOLO_MODEL", "yolov8n.pt")
YOLO_DEVICE = os.environ.get("YOLO_DEVICE", "cpu")
CONF_THRESHOLD = float(os.environ.get("CONF_THRESHOLD", "0.5"))


def load_model(model_path: str, device: str):
    """加载 YOLO 模型权重。"""
    model = YOLO(model_path)
    model.to(device)
    return model


def detect(model, image_path: str, threshold: float):
    """推理一张图片，返回检测结果。"""
    results = model(image_path, device=YOLO_DEVICE, conf=threshold)
    return results


def print_results(results):
    """打印检测结果：类别、置信度、框坐标。"""
    for result in results:
        boxes = result.boxes
        if len(boxes) == 0:
            print("未检测到物体")
            return
        for box in boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            xy = box.xyxy[0].tolist()
            # ultralytics 默认类别索引：0=person, 1=car, 2=cat, ...
            # 这里用 COCO 类别名映射
            class_names = ["person", "car", "cat", "dog", "backpack", "umbrella",
                           "handbag", "bottle", "chair", "table", "airplane", "bus"]
            if cls_id < len(class_names):
                name = class_names[cls_id]
            else:
                name = f"class_{cls_id}"
            print(f"  {name}  置信度 {conf:.2f}  框 {xy}")


def main():
    parser = argparse.ArgumentParser(description="YOLO 物体检测")
    parser.add_argument("-i", "--image", default="sample.jpg", help="图片路径")
    parser.add_argument("-m", "--model", default=YOLO_MODEL, help="模型权重路径")
    parser.add_argument("-d", "--device", default=YOLO_DEVICE, help="推理设备")
    parser.add_argument("-t", "--threshold", type=float, default=CONF_THRESHOLD, help="置信度阈值")
    args = parser.parse_args()

    print(f"加载模型：{args.model}，设备：{args.device}")
    model = load_model(args.model, args.device)

    print(f"推理图片：{args.image}")
    results = detect(model, args.image, args.threshold)

    print("\n检测结果：")
    print_results(results)


if __name__ == "__main__":
    main()