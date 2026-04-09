# -*- coding: utf-8 -*-
"""文件上传与 base64 图片保存工具"""
import base64
import uuid
import logging
from pathlib import Path
from typing import Optional

from flask import current_app

logger = logging.getLogger(__name__)

ALLOWED_BUCKETS = ('avatar', 'avatars', 'detection', 'cache')


def save_base64_image(base64_str: str, subdir: str) -> Optional[str]:
    """将 base64 编码的图片保存到上传目录，返回可访问的 URL 路径。"""
    if not base64_str:
        return None
    try:
        if ',' in base64_str:
            base64_str = base64_str.split(',', 1)[1]
        data = base64.b64decode(base64_str)
    except Exception as e:
        logger.warning('base64 解码失败: %s', e)
        return None
    upload_root = Path(current_app.config['UPLOAD_FOLDER'])
    folder = upload_root / subdir
    folder.mkdir(parents=True, exist_ok=True)
    name = f'{uuid.uuid4().hex}.jpg'
    path = folder / name
    path.write_bytes(data)
    return f'/api/static/{subdir}/{name}'


def save_uploaded_file(file_storage, bucket: str) -> Optional[dict]:
    """保存 Flask FileStorage 对象，返回 {url, bucket, objectKey}。"""
    if bucket not in ALLOWED_BUCKETS:
        return None
    if not file_storage or not file_storage.filename:
        return None
    ext = Path(file_storage.filename).suffix or '.jpg'
    if ext and not ext.startswith('.'):
        ext = '.' + ext
    name = f'{uuid.uuid4().hex}{ext}'
    root = Path(current_app.config['UPLOAD_FOLDER'])
    folder = root / bucket
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    file_storage.save(str(path))
    return {'url': f'/api/static/{bucket}/{name}', 'bucket': bucket, 'objectKey': name}
