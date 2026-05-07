# -*- coding: utf-8 -*-
"""
WebSocket 消息处理：路由消息类型，管理模拟推流生命周期。
"""
import json
import logging
from typing import Dict, Set

import gevent

from .simulator import run_simulator_loop

logger = logging.getLogger(__name__)

MSG_PING = 'ping'
MSG_CHECK_CAMERA = 'check_camera'
MSG_START_STREAM = 'start_stream'
MSG_STOP_STREAM = 'stop_stream'

_active_simulators: Dict[int, dict] = {}


def handle_ws_message(ws):
    """
    处理 WebSocket 连接的生命周期与消息路由。
    支持消息类型：ping、check_camera、start_stream、stop_stream。
    """
    owned_camera_ids: Set[int] = set()
    while True:
        try:
            raw = ws.receive()
        except Exception:
            break
        if raw is None:
            break
        if isinstance(raw, bytes):
            raw = raw.decode('utf-8', errors='replace')
        try:
            msg = json.loads(raw)
            typ = msg.get('type')
            data = msg.get('data') or {}
            _dispatch(ws, typ, data, owned_camera_ids)
        except (json.JSONDecodeError, TypeError):
            pass

    _cleanup_owned_simulators(owned_camera_ids)


def _dispatch(ws, typ, data, owned_camera_ids):
    handlers = {
        MSG_PING: lambda: _handle_ping(ws, data),
        MSG_CHECK_CAMERA: lambda: _handle_check_camera(ws, data),
        MSG_START_STREAM: lambda: _handle_start_stream(ws, data, owned_camera_ids),
        MSG_STOP_STREAM: lambda: _handle_stop_stream(ws, data, owned_camera_ids),
    }
    handler = handlers.get(typ)
    if handler:
        handler()


def _handle_ping(ws, data):
    ts = data.get('timestamp')
    ws.send(json.dumps({'type': 'pong', 'data': {'timestamp': ts}}))


def _handle_check_camera(ws, data):
    camera_id = data.get('cameraId')
    if camera_id is None:
        return
    is_simulated = data.get('isSimulated', False)
    status = 1 if is_simulated else 0
    ws.send(json.dumps({
        'type': 'camera_status',
        'data': {'cameraId': camera_id, 'status': status}
    }))


def _handle_start_stream(ws, data, owned_camera_ids):
    camera_id = data.get('cameraId')
    is_simulated = data.get('isSimulated', False)
    if camera_id is None or not is_simulated:
        return

    if camera_id in _active_simulators:
        _active_simulators[camera_id]['stop'][0] = True
        gevent.sleep(0.3)

    if camera_id not in _active_simulators:
        stop_ref = [False]
        video_path = (
            data.get('simulatedVideoPath')
            or data.get('simulated_video_path')
            or ''
        ).strip() or None

        playback_speed = float(data.get('playbackSpeed', 1.0)) if data.get('playbackSpeed') is not None else 1.0
        detection_interval = float(data.get('detectionInterval', 5.0)) if data.get('detectionInterval') is not None else 5.0

        def _run():
            try:
                run_simulator_loop(ws, camera_id, lambda: stop_ref[0], video_path_override=video_path, playback_speed=playback_speed, detection_interval=detection_interval)
            finally:
                _active_simulators.pop(camera_id, None)

        g = gevent.spawn(_run)
        _active_simulators[camera_id] = {'stop': stop_ref, 'greenlet': g}
        logger.info('模拟推流已启动: camera_id=%s', camera_id)

    owned_camera_ids.add(camera_id)


def _handle_stop_stream(ws, data, owned_camera_ids):
    camera_id = data.get('cameraId')
    if camera_id is None:
        return
    if camera_id in _active_simulators:
        _active_simulators[camera_id]['stop'][0] = True
        logger.info('模拟推流已停止: camera_id=%s', camera_id)
    if camera_id in owned_camera_ids:
        owned_camera_ids.remove(camera_id)


def _cleanup_owned_simulators(owned_camera_ids):
    """连接关闭时仅停止本连接启动的模拟流，避免影响其他客户端。"""
    for camera_id in list(owned_camera_ids):
        if camera_id in _active_simulators:
            _active_simulators[camera_id]['stop'][0] = True
