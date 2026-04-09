# -*- coding: utf-8 -*-
"""
算法服务入口。默认监听 5000，提供 /api/health、/api/classify、/api/analysis 与 WebSocket /ws。
需先启动主后端（默认 8080），并可选配置 WEIGHTS_CLS 指向 YOLO 分类权重。
"""
import json
import gevent
from flask import Flask
from flask_cors import CORS

from config import WEIGHTS_CLS
from api import health_bp, classify_bp, analysis_bp
from stream_simulator import run_simulator_loop
from utils.model import preload_model

app = Flask(__name__)
CORS(app, supports_credentials=True, origins=['http://localhost:3000', 'http://127.0.0.1:3000'])

app.register_blueprint(health_bp, url_prefix='/api/health')
app.register_blueprint(classify_bp, url_prefix='/api/classify')
app.register_blueprint(analysis_bp, url_prefix='/api/analysis')

# 预加载模型
print('[algo] 正在预加载模型...')
preload_result = preload_model()
if preload_result:
    print('[algo] 模型预加载成功')
else:
    print('[algo] 模型预加载失败或模型文件不存在，将在首次推理时尝试加载')

# 模拟推流：camera_id -> {'stop': [False], 'greenlet': Greenlet}
_active_simulators = {}


def _handle_ws_message(ws):
    """使用 gevent-websocket 原生接口处理消息，避免 simple_websocket 线程与 greenlet 冲突。"""
    owned_camera_ids = set()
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
            if typ == 'ping':
                ws.send(json.dumps({'type': 'pong', 'data': {'timestamp': data.get('timestamp')}}))
            elif typ == 'check_camera':
                camera_id = data.get('cameraId')
                if camera_id is not None:
                    # 模拟摄像头可统一返回在线
                    is_simulated = data.get('isSimulated', False)
                    status = 1 if is_simulated else 0
                    ws.send(json.dumps({
                        'type': 'camera_status',
                        'data': {'cameraId': camera_id, 'status': status}
                    }))
            elif typ == 'start_stream':
                camera_id = data.get('cameraId')
                is_simulated = data.get('isSimulated', False)
                if camera_id is not None and is_simulated:
                    # 若该摄像头已在推流，先停止再按最新路径重新启动
                    if camera_id in _active_simulators:
                        _active_simulators[camera_id]['stop'][0] = True
                        # 等待一小段时间让旧协程退出后再启动新的
                        gevent.sleep(0.3)
                    if camera_id not in _active_simulators:
                        stop_ref = [False]
                        video_path = (data.get('simulatedVideoPath') or data.get('simulated_video_path') or '').strip() or None

                        def _run():
                            try:
                                run_simulator_loop(ws, camera_id, lambda: stop_ref[0], video_path_override=video_path)
                            finally:
                                _active_simulators.pop(camera_id, None)

                        g = gevent.spawn(_run)
                        _active_simulators[camera_id] = {'stop': stop_ref, 'greenlet': g}
                    owned_camera_ids.add(camera_id)
            elif typ == 'stop_stream':
                camera_id = data.get('cameraId')
                if camera_id is not None and camera_id in _active_simulators:
                    _active_simulators[camera_id]['stop'][0] = True
                if camera_id in owned_camera_ids:
                    owned_camera_ids.remove(camera_id)
        except (json.JSONDecodeError, TypeError):
            pass

    # 连接关闭时仅停止本连接启动的模拟流，避免影响其他客户端
    for camera_id in list(owned_camera_ids):
        if camera_id in _active_simulators:
            _active_simulators[camera_id]['stop'][0] = True


def wsgi_app(environ, start_response):
    """WSGI 入口：/ws 走 gevent-websocket，其余走 Flask。"""
    if environ.get('PATH_INFO') == '/ws' and 'wsgi.websocket' in environ:
        ws = environ['wsgi.websocket']
        _handle_ws_message(ws)
        return []
    return app(environ, start_response)


if __name__ == '__main__':
    import signal
    import sys
    from pathlib import Path
    from gevent import pywsgi
    from geventwebsocket.handler import WebSocketHandler

    p = Path(WEIGHTS_CLS)
    if p.is_file():
        print(f'[algo] 使用分类权重: {WEIGHTS_CLS}')
    else:
        print(f'[algo] 未找到权重 {WEIGHTS_CLS}，分类将使用占位结果；可将 YOLO 分类 .pt 放到 algo-service/weights/ 并设置 WEIGHTS_CLS')
    print('[algo] WebSocket /ws 已启用，监听 0.0.0.0:5000')
    server = pywsgi.WSGIServer(('0.0.0.0', 5000), wsgi_app, handler_class=WebSocketHandler)

    def _shutdown(*_):
        print('\n[algo] 已停止（Ctrl+C）')
        try:
            server.stop(timeout=1)
        except Exception:
            pass
        sys.exit(0)

    _orig_excepthook = sys.excepthook
    def _excepthook(typ, value, tb):
        if typ is KeyboardInterrupt:
            _shutdown()
        _orig_excepthook(typ, value, tb)
    sys.excepthook = _excepthook

    try:
        signal.signal(signal.SIGINT, _shutdown)
    except (ValueError, OSError):
        pass
    if hasattr(signal, 'SIGBREAK'):
        try:
            signal.signal(signal.SIGBREAK, _shutdown)
        except (ValueError, OSError):
            pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        _shutdown()
