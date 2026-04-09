# -*- coding: utf-8 -*-
from flask import Blueprint, request
from extensions import db
from models import Camera, User, DetectionRecord
from utils.response import success, fail
from utils.jwt_utils import login_required
from sqlalchemy import func

camera_bp = Blueprint('camera', __name__, url_prefix='')


def _camera_query_scope(current_user_id, is_admin):
    """普通用户只能看自己创建的摄像头，管理员看全部"""
    q = Camera.query
    if not is_admin:
        q = q.filter(Camera.user_id == current_user_id)
    return q


@camera_bp.get('/page')
@login_required
def page(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin)
    params = request.args
    current = max(1, int(params.get('current', 1)))
    size = min(100, max(1, int(params.get('size', 10))))
    if params.get('name'):
        q = q.filter(Camera.name.like(f'%{params.get("name")}%'))
    if params.get('location'):
        q = q.filter(Camera.location.like(f'%{params.get("location")}%'))
    if params.get('status') is not None and params.get('status') != '':
        q = q.filter(Camera.status == int(params.get('status')))
    total = q.count()
    items = q.order_by(Camera.id.desc()).offset((current - 1) * size).limit(size).all()
    records = [c.to_dict(with_user=is_admin) for c in items]
    pages = (total + size - 1) // size if size else 0
    return success({
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    })


@camera_bp.get('/<int:camera_id>')
@login_required
def get_one(camera_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id)
    cam = q.first()
    if not cam:
        return fail('摄像头不存在', 404)
    return success(cam.to_dict(with_user=is_admin))


@camera_bp.post('')
@login_required
def create(current_user_id):
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    location = (data.get('location') or '').strip()
    if not name:
        return fail('设备名称不能为空')
    if not location:
        return fail('安装位置不能为空')
    rtsp_url = (data.get('rtspUrl') or data.get('rtsp_url') or '').strip() or None
    is_simulated = bool(data.get('isSimulated') or data.get('is_simulated'))
    simulated_video_path = (data.get('simulatedVideoPath') or data.get('simulated_video_path') or '').strip() or None
    longitude = data.get('longitude')
    latitude = data.get('latitude')
    if longitude is not None:
        try:
            longitude = float(longitude)
        except (TypeError, ValueError):
            longitude = None
    if latitude is not None:
        try:
            latitude = float(latitude)
        except (TypeError, ValueError):
            latitude = None
    cam = Camera(
        name=name,
        location=location,
        rtsp_url=rtsp_url,
        is_simulated=is_simulated,
        simulated_video_path=simulated_video_path,
        longitude=longitude,
        latitude=latitude,
        status=1,
        user_id=current_user_id,
    )
    db.session.add(cam)
    db.session.commit()
    return success(cam.id)


@camera_bp.put('')
@login_required
def update(current_user_id):
    data = request.get_json() or {}
    cid = data.get('id')
    if not cid:
        return fail('缺少摄像头ID')
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == int(cid))
    cam = q.first()
    if not cam:
        return fail('摄像头不存在', 404)
    if 'name' in data and data.get('name') is not None:
        cam.name = (data.get('name') or '').strip()
    if 'location' in data and data.get('location') is not None:
        cam.location = (data.get('location') or '').strip()
    if 'rtspUrl' in data:
        cam.rtsp_url = (data.get('rtspUrl') or '').strip() or None
    if 'rtsp_url' in data:
        cam.rtsp_url = (data.get('rtsp_url') or '').strip() or None
    if 'isSimulated' in data or 'is_simulated' in data:
        cam.is_simulated = bool(data.get('isSimulated') or data.get('is_simulated'))
    if 'simulatedVideoPath' in data or 'simulated_video_path' in data:
        cam.simulated_video_path = (data.get('simulatedVideoPath') or data.get('simulated_video_path') or '').strip() or None
    if 'status' in data:
        cam.status = int(data.get('status'))
    if 'longitude' in data:
        try:
            cam.longitude = float(data.get('longitude')) if data.get('longitude') is not None else None
        except (TypeError, ValueError):
            pass
    if 'latitude' in data:
        try:
            cam.latitude = float(data.get('latitude')) if data.get('latitude') is not None else None
        except (TypeError, ValueError):
            pass
    db.session.commit()
    return success()


@camera_bp.delete('/<int:camera_id>')
@login_required
def delete(camera_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id)
    cam = q.first()
    if not cam:
        return fail('摄像头不存在', 404)
    db.session.delete(cam)
    db.session.commit()
    return success()


@camera_bp.put('/<int:camera_id>/status')
@login_required
def update_status(camera_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id)
    cam = q.first()
    if not cam:
        return fail('摄像头不存在', 404)
    data = request.get_json() or {}
    status = int(data.get('status', 1))
    if status not in (0, 1):
        return fail('状态值无效')
    cam.status = status
    db.session.commit()
    return success()


@camera_bp.get('/map')
@login_required
def map_data(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _camera_query_scope(current_user_id, is_admin)
    cams = q.all()
    # 每个摄像头的检测记录数
    counts = db.session.query(
        DetectionRecord.camera_id,
        func.count(DetectionRecord.id).label('cnt')
    ).group_by(DetectionRecord.camera_id).all()
    count_map = {r.camera_id: r.cnt for r in counts}
    out = []
    for c in cams:
        out.append({
            'id': c.id,
            'name': c.name,
            'location': c.location,
            'longitude': float(c.longitude) if c.longitude is not None else 0,
            'latitude': float(c.latitude) if c.latitude is not None else 0,
            'status': c.status,
            'violationCount': count_map.get(c.id, 0),
            'noHelmetCount': 0,
            'illegalPassengerCount': 0,
        })
    return success(out)
