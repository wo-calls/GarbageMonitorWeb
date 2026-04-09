# -*- coding: utf-8 -*-
"""文件上传与下载"""
import logging
from pathlib import Path

from flask import Blueprint, request, current_app, send_from_directory

from utils.response import success, fail
from utils.jwt_utils import login_required
from utils.upload import ALLOWED_BUCKETS, save_uploaded_file

logger = logging.getLogger(__name__)

file_bp = Blueprint('file', __name__, url_prefix='')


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
    result = save_uploaded_file(f, bucket)
    if not result:
        return fail('文件保存失败', 500)
    return success(result)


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
