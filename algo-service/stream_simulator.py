# -*- coding: utf-8 -*-
"""
模拟摄像头推流：从本地视频文件逐帧读取，YOLO 检测后通过 WebSocket 推送 detection_result。
"""
import base64
import json
import time
from pathlib import Path

from config import (
    BASE_DIR,
    SIMULATED_VIDEO_PATH,
    SIMULATED_FRAME_INTERVAL,
    SIMULATED_SAVE_RECORD_INTERVAL,
)
from utils.model import predict_detections_from_bytes

# 每帧间隔（秒），约 10fps
FRAME_INTERVAL = SIMULATED_FRAME_INTERVAL

# 有检测结果时，至少间隔多少秒才触发一次「保存检测记录」（避免刷库）
SAVE_RECORD_INTERVAL = SIMULATED_SAVE_RECORD_INTERVAL


def _get_video_path():
    p = Path(SIMULATED_VIDEO_PATH)
    if p.is_file():
        return str(p)
    # 兼容未安装 opencv 时仅做占位
    return None


def _resolve_video_path(override: str):
    """将前端传入的路径解析为绝对路径：相对路径相对于 BASE_DIR，绝对路径直接使用。"""
    if not override or not override.strip():
        return None
    # 统一为正斜杠，避免 Windows 反斜杠导致路径错误
    override = override.strip().replace('\\', '/')
    # 兼容新旧前缀：algo-service/demo_videos/xxx 或 algo_service/demo_videos/xxx
    lower_override = override.lower()
    if lower_override.startswith('algo-service/'):
        override = override[13:]
    elif lower_override.startswith('algo_service/'):
        override = override[13:]
    p = Path(override)
    if p.is_absolute():
        return str(p) if p.is_file() else None
    # 相对 algo-service 目录（支持 demo_videos/sample1.mp4 或 demo_videos\\sample1.mp4）
    resolved = BASE_DIR / override
    if resolved.is_file():
        return str(resolved)
    # Windows 下再试一次用 Path 拼接后的原生路径
    return None


def _draw_detections(frame, detections):
    """
    在 BGR 帧上绘制检测框与标签，修改 frame 并返回。
    detections: list of {bbox: [x1,y1,x2,y2], class, confidence, ...}
    """
    import cv2
    for det in detections:
        bbox = det.get('bbox')
        if not bbox or len(bbox) < 4:
            continue
        x1, y1, x2, y2 = [int(round(x)) for x in bbox[:4]]
        label = det.get('class') or det.get('class_zh') or 'object'
        conf = det.get('confidence', 0)
        label_text = f'{label} {conf:.2f}'
        # 框颜色 (BGR)，绿色
        color = (0, 255, 0)
        thickness = 2
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
        # 标签背景与文字
        (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), color, -1)
        cv2.putText(
            frame, label_text, (x1 + 2, y1 - 4),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA
        )
    return frame


def run_simulator_loop(ws, camera_id, stop_flag, video_path_override=None):
    """
    在 gevent 协程中运行：打开本地视频，逐帧检测并推送。
    stop_flag: 可调用的 getter，返回 True 时退出循环。
    video_path_override: 可选，设备自定义视频路径（相对 algo 目录或绝对路径）；为空则使用环境变量默认。
    """
    try:
        import cv2
    except ImportError:
        _send_error(ws, camera_id, 'opencv-python 未安装，无法运行模拟推流')
        return
    
    # 解析视频路径
    if video_path_override:
        path = _resolve_video_path(video_path_override)
        if not path:
            _send_error(ws, camera_id, f'未找到指定视频文件: {video_path_override}')
            return
    else:
        path = _get_video_path()
        if not path:
            _send_error(ws, camera_id, f'未找到模拟视频文件，请检查配置: {SIMULATED_VIDEO_PATH}')
            return
    
    print(f'[stream] 正在打开视频文件: {path}')
    
    # 先默认方式打开，失败则尝试 FFmpeg 后端（兼容更多编码）
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        cap = cv2.VideoCapture(path, cv2.CAP_FFMPEG)
    if not cap.isOpened():
        _send_error(ws, camera_id, f'无法打开视频文件，请确认文件存在且格式正确: {path}')
        return
    
    print(f'[stream] 视频文件打开成功: {path}')
    
    try:
        import gevent
        last_save_time = 0.0
        frame_index = 0
        while not stop_flag():
            ret, frame = cap.read()
            if not ret:
                # 视频结束，重新播放
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            if frame is None or frame.size == 0:
                gevent.sleep(FRAME_INTERVAL)
                continue
            
            frame_index += 1
            
            try:
                _, buf = cv2.imencode('.jpg', frame)
                if buf is None:
                    gevent.sleep(FRAME_INTERVAL)
                    continue
                image_bytes = buf.tobytes()
            except Exception:
                gevent.sleep(FRAME_INTERVAL)
                continue
            
            detections, width, height = predict_detections_from_bytes(image_bytes)
            if width == 0:
                height, width = frame.shape[:2]
            # 在帧上绘制检测框后再编码输出
            if detections:
                _draw_detections(frame, detections)
            try:
                _, buf = cv2.imencode('.jpg', frame)
                image_bytes = buf.tobytes()
            except Exception:
                gevent.sleep(FRAME_INTERVAL)
                continue
            has_garbage = len(detections) > 0
            now = time.time()
            should_save = has_garbage and (now - last_save_time) >= SAVE_RECORD_INTERVAL
            if should_save:
                last_save_time = now
            # 使用已绘制检测框的帧（上面 imencode 得到的 image_bytes）
            frame_b64 = base64.b64encode(image_bytes).decode('ascii')
            payload = {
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
            try:
                ws.send(json.dumps(payload))
            except Exception:
                break
            gevent.sleep(FRAME_INTERVAL)
    except Exception as e:
        print(f'[stream] 视频流处理异常: {e}')
        _send_error(ws, camera_id, f'视频流处理异常: {str(e)}')
    finally:
        cap.release()
        print(f'[stream] 视频流已停止: camera_id={camera_id}')


def _send_error(ws, camera_id, message):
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
