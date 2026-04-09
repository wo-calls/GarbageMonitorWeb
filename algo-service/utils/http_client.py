# -*- coding: utf-8 -*-
"""从主后端拉取图片等"""
import requests
from flask import request


def get_backend_headers():
    """优先使用 BACKEND_TOKEN，否则转发前端请求的 Authorization"""
    from config import BACKEND_TOKEN
    if BACKEND_TOKEN:
        return {'Authorization': f'Bearer {BACKEND_TOKEN}'}
    auth = request.headers.get('Authorization')
    if auth:
        return {'Authorization': auth}
    return {}


def fetch_image_bytes(bucket: str, key: str) -> bytes:
    """从主后端下载图片二进制。bucket/key 对应 /api/static/<bucket>/<key>"""
    from config import BACKEND_URL
    url = f'{BACKEND_URL.rstrip("/")}/api/static/{bucket}/{key}'
    r = requests.get(url, headers=get_backend_headers(), timeout=30)
    r.raise_for_status()
    return r.content
