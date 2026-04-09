# -*- coding: utf-8 -*-
"""管理端统计等接口"""
from flask import Blueprint
from extensions import db
from models import User, Camera, DetectionRecord
from utils.response import success
from utils.jwt_utils import login_required, admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='')


@admin_bp.get('/stats')
@login_required
@admin_required
def stats(current_user_id, current_user):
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
