# -*- coding: utf-8 -*-
"""管理端统计接口"""
import logging

from flask import Blueprint

from extensions import db
from models import User, Camera, DetectionRecord
from utils.response import success, fail
from utils.jwt_utils import login_required
from utils.permission import is_admin_user

logger = logging.getLogger(__name__)

admin_bp = Blueprint('admin', __name__, url_prefix='')


@admin_bp.get('/stats')
@login_required
def stats(current_user_id):
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    user_count = db.session.query(User).count()
    camera_count = db.session.query(Camera).count()
    record_count = db.session.query(DetectionRecord).count()
    online_cameras = db.session.query(Camera).filter(Camera.status == 1).count()
    return success({
        'userCount': user_count,
        'cameraCount': camera_count,
        'recordCount': record_count,
        'onlineCameraCount': online_cameras,
    })
