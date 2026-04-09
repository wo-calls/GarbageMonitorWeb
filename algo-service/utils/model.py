# -*- coding: utf-8 -*-
"""
YOLO 分类/检测模型封装。支持分类模型（.probs）与检测模型（.boxes，取主要类别）。
若未安装 ultralytics 或权重不存在，则返回占位结果。
"""
from pathlib import Path
import io
import threading

from config import WEIGHTS_CLS, DEFAULT_CLASSES, CLASS_TO_CATEGORY

_model = None
_model_lock = threading.Lock()
_model_loading = False


def _load_model():
    global _model, _model_loading
    with _model_lock:
        if _model is not None:
            return _model
        if _model_loading:
            return None
        _model_loading = True
        path = Path(WEIGHTS_CLS)
        if not path.is_file():
            _model_loading = False
            return None
        try:
            from ultralytics import YOLO
            print(f'[model] 正在加载模型: {path}')
            _model = YOLO(str(path))
            print(f'[model] 模型加载完成')
            return _model
        except Exception as e:
            print(f'[model] 模型加载失败: {e}')
            return None
        finally:
            _model_loading = False


def preload_model():
    """预加载模型，避免首次推理时的延迟"""
    _load_model()
    return _model is not None


def predict_from_bytes(image_bytes: bytes):
    """
    对图片二进制做分类/检测推理。
    分类模型：用 probs 取 top1；检测模型：用 boxes 取出现最多的类别。
    返回 (class_id, class_name, confidence, category)，category 为四种垃圾大类之一。
    """
    model = _load_model()
    if model is None:
        return (0, DEFAULT_CLASSES.get(0, '快餐盒'), 0.85, CLASS_TO_CATEGORY.get(0, '其他垃圾'))
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        results = model.predict(img, verbose=False)
        if not results:
            return (None, None, 0.0, None)
        r = results[0]
        names = getattr(r, 'names', None) or {}
        # 分类模型
        if hasattr(r, 'probs') and r.probs is not None:
            top1 = r.probs.top1
            conf = float(r.probs.top1conf)
            name = names.get(top1, DEFAULT_CLASSES.get(top1, f'class_{top1}'))
            category = CLASS_TO_CATEGORY.get(int(top1), '其他垃圾')
            return (int(top1), name, conf, category)
        # 检测模型：取置信度最高的框的类别，若无框则占位
        if hasattr(r, 'boxes') and r.boxes is not None and len(r.boxes):
            cls = r.boxes.cls
            confs = r.boxes.conf
            if len(cls) and len(confs):
                idx = int(confs.argmax())
                class_id = int(cls[idx])
                conf = float(confs[idx])
                name = names.get(class_id, DEFAULT_CLASSES.get(class_id, f'class_{class_id}'))
                category = CLASS_TO_CATEGORY.get(class_id, '其他垃圾')
                return (class_id, name, conf, category)
        return (0, DEFAULT_CLASSES.get(0, '快餐盒'), 0.0, CLASS_TO_CATEGORY.get(0, '其他垃圾'))
    except Exception:
        return (None, None, 0.0, None)


def predict_detections_from_bytes(image_bytes: bytes):
    """
    对图片二进制做检测推理，返回 (detections, width, height)。
    detections: list of {class, class_zh, confidence, bbox, category, category_zh}，
    bbox 为像素坐标，category/category_zh 为四种垃圾大类之一。
    """
    model = _load_model()
    if model is None:
        return [], 0, 0
    try:
        from PIL import Image
        import numpy as np
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        w, h = img.size
        results = model.predict(img, verbose=False)
        if not results:
            return [], w, h
        r = results[0]
        names = getattr(r, 'names', None) or {}
        out = []
        if hasattr(r, 'boxes') and r.boxes is not None and len(r.boxes):
            xyxy = r.boxes.xyxy.cpu().numpy()
            cls = r.boxes.cls.cpu().numpy()
            confs = r.boxes.conf.cpu().numpy()
            for i in range(len(cls)):
                class_id = int(cls[i])
                conf = float(confs[i])
                box = [float(x) for x in xyxy[i]]
                name = names.get(class_id, DEFAULT_CLASSES.get(class_id, f'class_{class_id}'))
                category = CLASS_TO_CATEGORY.get(class_id, '其他垃圾')
                out.append({
                    'class': name,
                    'class_zh': DEFAULT_CLASSES.get(class_id, name),
                    'confidence': conf,
                    'bbox': box,
                    'category': category,
                    'category_zh': category,
                })
        return out, w, h
    except Exception:
        return [], 0, 0
