# -*- coding: utf-8 -*-
"""
YOLO 分类/检测模型封装。支持分类模型（.probs）与检测模型（.boxes，取主要类别）。
若未安装 ultralytics 或权重不存在，则返回占位结果。
"""
import io
import logging
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from config import cfg
from constants import DEFAULT_CLASSES, CLASS_TO_CATEGORY

logger = logging.getLogger(__name__)

ClassifyResult = Tuple[Optional[int], Optional[str], Optional[float], Optional[str]]
DetectResult = Tuple[List[Dict[str, Any]], int, int]


class ModelManager:
    """线程安全的 YOLO 模型管理器。"""

    def __init__(self):
        self._model = None
        self._lock = threading.Lock()
        self._loading = False

    def load(self):
        with self._lock:
            if self._model is not None:
                return self._model
            if self._loading:
                return None
            self._loading = True
            path = Path(cfg.WEIGHTS_CLS)
            if not path.is_file():
                self._loading = False
                return None
            try:
                from ultralytics import YOLO
                logger.info('正在加载模型: %s', path)
                self._model = YOLO(str(path))
                logger.info('模型加载完成')
                return self._model
            except Exception as e:
                logger.error('模型加载失败: %s', e)
                return None
            finally:
                self._loading = False

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def preload(self) -> bool:
        self.load()
        return self.is_loaded

    def _get_or_load(self):
        if self._model is not None:
            return self._model
        return self.load()

    def classify(self, image_bytes: bytes) -> ClassifyResult:
        """对图片二进制做分类/检测推理，返回 (class_id, class_name, confidence, category)。"""
        model = self._get_or_load()
        if model is None:
            return self._placeholder_classify()
        try:
            from PIL import Image
            img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            results = model.predict(img, verbose=False)
            if not results:
                return (None, None, 0.0, None)
            return self._parse_classify_result(results[0])
        except Exception as e:
            logger.warning('分类推理异常: %s', e)
            return (None, None, 0.0, None)

    def detect(self, image_bytes: bytes) -> DetectResult:
        """对图片二进制做检测推理，返回 (detections, width, height)。"""
        model = self._get_or_load()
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
            return self._parse_detect_result(results[0], w, h)
        except Exception as e:
            logger.warning('检测推理异常: %s', e)
            return [], 0, 0

    @staticmethod
    def _placeholder_classify() -> ClassifyResult:
        return (0, DEFAULT_CLASSES.get(0, '快餐盒'), 0.85, CLASS_TO_CATEGORY.get(0, '其他垃圾'))

    @staticmethod
    def _parse_classify_result(r) -> ClassifyResult:
        names = getattr(r, 'names', None) or {}
        if hasattr(r, 'probs') and r.probs is not None:
            top1 = r.probs.top1
            conf = float(r.probs.top1conf)
            name = names.get(top1, DEFAULT_CLASSES.get(top1, f'class_{top1}'))
            category = CLASS_TO_CATEGORY.get(int(top1), '其他垃圾')
            return (int(top1), name, conf, category)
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

    @staticmethod
    def _parse_detect_result(r, width: int, height: int) -> DetectResult:
        names = getattr(r, 'names', None) or {}
        out: List[Dict[str, Any]] = []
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
        return out, width, height


model_manager = ModelManager()


def preload_model() -> bool:
    return model_manager.preload()


def predict_from_bytes(image_bytes: bytes) -> ClassifyResult:
    return model_manager.classify(image_bytes)


def predict_detections_from_bytes(image_bytes: bytes) -> DetectResult:
    return model_manager.detect(image_bytes)
