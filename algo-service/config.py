# -*- coding: utf-8 -*-
"""算法服务配置"""
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')


@dataclass(frozen=True)
class ServiceConfig:
    BACKEND_URL: str = os.environ.get('BACKEND_URL', 'http://127.0.0.1:8080')
    BACKEND_TOKEN: str = os.environ.get('BACKEND_TOKEN', '')
    WEIGHTS_CLS: str = os.environ.get('WEIGHTS_CLS') or str(BASE_DIR / 'models' / 'best0612.pt')
    SIMULATED_VIDEO_PATH: str = os.environ.get('SIMULATED_VIDEO_PATH') or str(BASE_DIR / 'videos' / 'sample1.mp4')
    SIMULATED_FRAME_INTERVAL: float = float(os.environ.get('SIMULATED_FRAME_INTERVAL', '0.1'))
    SIMULATED_SAVE_RECORD_INTERVAL: float = float(os.environ.get('SIMULATED_SAVE_RECORD_INTERVAL', '5.0'))
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'INFO').upper()
    CORS_ORIGINS: tuple = ('http://localhost:3000', 'http://127.0.0.1:3000')
    HOST: str = '0.0.0.0'
    PORT: int = 5000


cfg = ServiceConfig()


def setup_logging(level: str = None):
    log_level = getattr(logging, (level or cfg.LOG_LEVEL), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format='[%(asctime)s] %(levelname)s %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )


setup_logging()
