# -*- coding: utf-8 -*-
"""文件上传与下载（头像、检测图片等），可与主后端同机部署，前端 VITE_FILE_URL 指向主后端 /api 即可。"""
import uuid
from pathlib import Path
from flask import Blueprint, request, current_app, send_from_directory
from utils.response import success, fail
from utils.jwt_utils import login_required

file_bp = Blueprint('file', __name__, url_prefix='')

# 支持 avatar / avatars 两种桶名，避免前端历史使用 avatars 时 404
ALLOWED_BUCKETS = ('avatar', 'avatars', 'detection', 'cache')


@file_bp.route('/upload/<bucket>', methods=['POST'])
@login_required
def upload(bucket, current_user_id):
    if bucket not in ALLOWED_BUCKETS:
        return fail('不支持的 bucket', 400)
    if 'file' not in request.files:
        return fail('请选择文件', 400)
    f = request.files['file']
    if not f.filename:
        return fail('请选择文件', 400)
    ext = Path(f.filename).suffix or '.jpg'
    if ext and not ext.startswith('.'):
        ext = '.' + ext
    name = f'{uuid.uuid4().hex}{ext}'
    root = Path(current_app.config['UPLOAD_FOLDER'])
    folder = root / bucket
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    f.save(str(path))
    # 返回可访问 URL：与主站同源时用 /api/static/...
    url = f'/api/static/{bucket}/{name}'
    return success({'url': url, 'bucket': bucket, 'objectKey': name})


@file_bp.get('/<bucket>/<path:object_key>')
def get(bucket, object_key):
    if bucket not in ALLOWED_BUCKETS or '..' in object_key or not (object_key or '').strip():
        return fail('文件不存在', 404)
    root = Path(current_app.config['UPLOAD_FOLDER'])
    folder = root / bucket
    if not folder.is_dir():
        return fail('文件不存在', 404)
    path = folder / object_key
    if not path.is_file():
        return fail('文件不存在', 404)
    return send_from_directory(folder, object_key)
