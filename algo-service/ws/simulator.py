# -*- coding: utf-8 -*-
"""
模拟摄像头推流：从本地视频文件逐帧读取，YOLO 检测后通过 WebSocket 推送 detection_result。
"""
import base64
import json
import logging
import time
from pathlib import Path
from typing import Callable, List, Optional

from config import cfg, BASE_DIR
from utils.model import predict_detections_from_bytes

logger = logging.getLogger(__name__)


def _resolve_video_path(override: str) -> Optional[str]:
    """将前端传入的路径解析为绝对路径：相对路径相对于 BASE_DIR，绝对路径直接使用。"""
    if not override or not override.strip():
        return None
    override = override.strip().replace('\\', '/')
    lower = override.lower()
    if lower.startswith('algo-service/'):
        override = override[13:]
    elif lower.startswith('algo_service/'):
        override = override[13:]
    p = Path(override)
    if p.is_absolute():
        return str(p) if p.is_file() else None
    resolved = BASE_DIR / override
    return str(resolved) if resolved.is_file() else None


def _get_default_video_path() -> Optional[str]:
    p = Path(cfg.SIMULATED_VIDEO_PATH)
    return str(p) if p.is_file() else None


def _open_video(path: str):
    """打开视频文件，返回 cv2.VideoCapture 或 None。"""
    import cv2
    cap = cv2.VideoCapture(path)
    if cap.isOpened():
        return cap
    cap = cv2.VideoCapture(path, cv2.CAP_FFMPEG)
    if cap.isOpened():
        return cap
    return None


def _encode_frame(frame) -> Optional[bytes]:
    """将 BGR 帧编码为 JPEG 字节。"""
    import cv2
    try:
        _, buf = cv2.imencode('.jpg', frame)
        if buf is None:
            return None
        return buf.tobytes()
    except Exception:
        return None


def _draw_detections(frame, detections: list):
    """在 BGR 帧上绘制检测框与标签。"""
    import cv2
    for det in detections:
        bbox = det.get('bbox')
        if not bbox or len(bbox) < 4:
            continue
        x1, y1, x2, y2 = [int(round(x)) for x in bbox[:4]]
        label = det.get('class') or det.get('class_zh') or 'object'
        conf = det.get('confidence', 0)
        label_text = f'{label} {conf:.2f}'
        color = (0, 255, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), color, -1)
        cv2.putText(
            frame, label_text, (x1 + 2, y1 - 4),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA
        )
    return frame


def _build_payload(camera_id: int, frame_b64: str, width: int, height: int,
                   detections: list, has_garbage: bool, should_save: bool) -> dict:
    return {
        'type': 'detection_result',
        'data': {
            'cameraId': camera_id,
            'frame': frame_b64,
            'imageWidth': width,
            'imageHeight': height,
            'detections': detections,
            'has_garbage': has_garbage,
            'should_save': should_save,
            'serverDrawEnabled': bool(detections),
        },
    }


def _send_error(ws, camera_id: int, message: str):
    try:
        ws.send(json.dumps({
            'type': 'detection_result',
            'data': {
                'cameraId': camera_id,
                'error': message,
                'frame': None,
                'detections': [],
            },
        }))
    except Exception:
        pass


def run_simulator_loop(ws, camera_id: int, stop_flag: Callable[[], bool],
                       video_path_override: str = None,
                       playback_speed: float = 1.0,
                       detection_interval: float = 5.0):
    """
    在 gevent 协程中运行：打开本地视频，逐帧检测并推送。
    stop_flag: 可调用的 getter，返回 True 时退出循环。
    video_path_override: 可选，设备自定义视频路径。
    playback_speed: 播放速度倍率，1.0 表示按视频原始速度播放。
    detection_interval: 检测间隔（秒），控制多久保存一次检测记录。
    """
    try:
        import cv2
    except ImportError:
        _send_error(ws, camera_id, 'opencv-python 未安装，无法运行模拟推流')
        return

    if video_path_override:
        path = _resolve_video_path(video_path_override)
        if not path:
            _send_error(ws, camera_id, f'未找到指定视频文件: {video_path_override}')
            return
    else:
        path = _get_default_video_path()
        if not path:
            _send_error(ws, camera_id, f'未找到模拟视频文件，请检查配置: {cfg.SIMULATED_VIDEO_PATH}')
            return

    logger.info('正在打开视频文件: %s', path)
    cap = _open_video(path)
    if cap is None:
        _send_error(ws, camera_id, f'无法打开视频文件，请确认文件存在且格式正确: {path}')
        return

    # 读取视频原始 FPS，计算原始帧间隔
    original_fps = cap.get(cv2.CAP_PROP_FPS)
    if original_fps and original_fps > 0:
        original_frame_interval = 1.0 / original_fps
        logger.info('视频原始 FPS=%s, 原始帧间隔=%.4fs', original_fps, original_frame_interval)
    else:
        original_frame_interval = cfg.SIMULATED_FRAME_INTERVAL
        logger.info('无法获取视频 FPS，使用默认帧间隔=%.4fs', original_frame_interval)

    logger.info('视频文件打开成功: %s', path)
    _run_frame_loop(ws, camera_id, stop_flag, cap, playback_speed, original_frame_interval, detection_interval)
    cap.release()
    logger.info('视频流已停止: camera_id=%s', camera_id)


def _run_frame_loop(ws, camera_id: int, stop_flag: Callable[[], bool], cap,
                    playback_speed: float = 1.0, original_frame_interval: float = None,
                    detection_interval: float = 5.0):
    """逐帧读取、检测、推送的核心循环。每帧都推送实现流畅播放，检测按 detection_interval 间隔执行。"""
    import gevent

    frame_interval = original_frame_interval / playback_speed if original_frame_interval else cfg.SIMULATED_FRAME_INTERVAL
    last_detection_time = 0.0
    last_save_time = 0.0
    cached_detections = []
    cached_width = 0
    cached_height = 0

    while not stop_flag():
        ret, frame = cap.read()
        if not ret:
            cap.set(cap.CAP_PROP_POS_FRAMES, 0)
            continue
        if frame is None or frame.size == 0:
            gevent.sleep(frame_interval)
            continue

        now = time.time()
        height, width = frame.shape[:2]
        should_save = False

        # 按 detection_interval 秒级间隔执行检测
        if now - last_detection_time >= detection_interval:
            image_bytes = _encode_frame(frame)
            if image_bytes is not None:
                detections, det_width, det_height = predict_detections_from_bytes(image_bytes)
                cached_detections = detections
                cached_width = det_width if det_width > 0 else width
                cached_height = det_height if det_height > 0 else height
                last_detection_time = now

                has_garbage = len(cached_detections) > 0
                if has_garbage and (now - last_save_time) >= detection_interval:
                    should_save = True
                    last_save_time = now

        # 使用缓存的检测结果绘制框，实现每帧都有框显示
        display_detections = cached_detections
        display_width = cached_width if cached_width > 0 else width
        display_height = cached_height if cached_height > 0 else height

        if display_detections:
            _draw_detections(frame, display_detections)

        annotated_bytes = _encode_frame(frame)
        if annotated_bytes is None:
            gevent.sleep(frame_interval)
            continue

        has_garbage = len(display_detections) > 0
        frame_b64 = base64.b64encode(annotated_bytes).decode('ascii')
        payload = _build_payload(camera_id, frame_b64, display_width, display_height, display_detections, has_garbage, should_save)
        try:
            ws.send(json.dumps(payload))
        except Exception:
            break
        gevent.sleep(frame_interval)
