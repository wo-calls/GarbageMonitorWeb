# -*- coding: utf-8 -*-
"""
算法服务入口。默认监听 5000，提供 /api/health、/api/classify、/api/analysis 与 WebSocket /ws。
需先启动主后端（默认 8080），并可选配置 WEIGHTS_CLS 指向 YOLO 分类权重。
"""
import logging
import signal
import sys
from pathlib import Path

import gevent
from flask import Flask
from flask_cors import CORS
from gevent import pywsgi
from geventwebsocket.handler import WebSocketHandler

from config import cfg
from api import health_bp, classify_bp, analysis_bp
from ws.handler import handle_ws_message
from utils.model import preload_model

logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """应用工厂：创建并配置 Flask 实例。"""
    app = Flask(__name__)
    CORS(app, supports_credentials=True, origins=list(cfg.CORS_ORIGINS))
    app.register_blueprint(health_bp, url_prefix='/api/health')
    app.register_blueprint(classify_bp, url_prefix='/api/classify')
    app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
    return app


app = create_app()


def wsgi_app(environ, start_response):
    """WSGI 入口：/ws 走 gevent-websocket，其余走 Flask。"""
    if environ.get('PATH_INFO') == '/ws' and 'wsgi.websocket' in environ:
        ws = environ['wsgi.websocket']
        handle_ws_message(ws)
        return []
    return app(environ, start_response)


def _setup_signals(server):
    """注册信号处理，优雅关闭服务。"""
    def _shutdown(*_):
        logger.info('已停止（Ctrl+C）')
        try:
            server.stop(timeout=1)
        except Exception:
            pass
        sys.exit(0)

    try:
        signal.signal(signal.SIGINT, _shutdown)
    except (ValueError, OSError):
        pass
    if hasattr(signal, 'SIGBREAK'):
        try:
            signal.signal(signal.SIGBREAK, _shutdown)
        except (ValueError, OSError):
            pass

    _orig_excepthook = sys.excepthook

    def _excepthook(typ, value, tb):
        if typ is KeyboardInterrupt:
            _shutdown()
        _orig_excepthook(typ, value, tb)

    sys.excepthook = _excepthook


def main():
    logger.info('正在预加载模型...')
    if preload_model():
        logger.info('模型预加载成功')
    else:
        logger.warning('模型预加载失败或模型文件不存在，将在首次推理时尝试加载')

    p = Path(cfg.WEIGHTS_CLS)
    if p.is_file():
        logger.info('使用分类权重: %s', cfg.WEIGHTS_CLS)
    else:
        logger.warning('未找到权重 %s，分类将使用占位结果', cfg.WEIGHTS_CLS)

    logger.info('WebSocket /ws 已启用，监听 %s:%s', cfg.HOST, cfg.PORT)
    server = pywsgi.WSGIServer((cfg.HOST, cfg.PORT), wsgi_app, handler_class=WebSocketHandler)
    _setup_signals(server)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
