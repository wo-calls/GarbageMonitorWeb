# -*- coding: utf-8 -*-
"""HTTP 客户端：与主后端通信"""
import logging
from typing import Optional

import requests

from config import cfg

logger = logging.getLogger(__name__)

_session: Optional[requests.Session] = None


def _get_session() -> requests.Session:
    global _session
    if _session is None:
        _session = requests.Session()
    return _session


def get_backend_headers(authorization: str = None) -> dict:
    """构建后端请求头。优先使用 BACKEND_TOKEN，否则使用传入的 authorization。"""
    if cfg.BACKEND_TOKEN:
        return {'Authorization': f'Bearer {cfg.BACKEND_TOKEN}'}
    if authorization:
        return {'Authorization': authorization}
    return {}


def fetch_image_bytes(bucket: str, key: str, authorization: str = None) -> bytes:
    """从主后端下载图片二进制。bucket/key 对应 /api/static/<bucket>/<key>"""
    url = f'{cfg.BACKEND_URL.rstrip("/")}/api/static/{bucket}/{key}'
    headers = get_backend_headers(authorization)
    resp = _get_session().get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    return resp.content


def backend_get(path: str, params: dict = None, authorization: str = None, timeout: int = 30) -> dict:
    """向后端发送 GET 请求，返回解析后的 JSON。"""
    url = f'{cfg.BACKEND_URL.rstrip("/")}{path}'
    headers = get_backend_headers(authorization)
    resp = _get_session().get(url, params=params, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.json()
