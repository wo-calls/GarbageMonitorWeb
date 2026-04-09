# -*- coding: utf-8 -*-
"""摄像头接口"""
import logging

from flask import Blueprint, request
from sqlalchemy import func

from extensions import db
from models import Camera, User, DetectionRecord
from utils.response import success, fail
from utils.jwt_utils import login_required
from utils.permission import get_user_and_role
from utils.pagination import parse_page_params, paginate

logger = logging.getLogger(__name__)

camera_bp = Blueprint('camera', __name__, url_prefix='')


def _camera_query_scope(current_user_id: int, is_admin: bool):
    q = Camera.query
    if not is_admin:
        q = q.filter(Camera.user_id == current_user_id)
    return q


def _parse_float(value):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@camera_bp.get('/page')
@login_required
def page(current_user_id):
    _, is_admin = get_user_and_role(current_user_id)
    q = _camera_query_scope(current_user_id, is_admin)
    params = request.args
    page_params = parse_page_params(params)
    if params.get('name'):
        q = q.filter(Camera.name.like(f'%{params.get("name")}%'))
    if params.get('location'):
        q = q.filter(Camera.location.like(f'%{params.get("location")}%'))
    if params.get('status') is not None and params.get('status') != '':
        q = q.filter(Camera.status == int(params.get('status')))
    q = q.order_by(Camera.id.desc())
    return success(paginate(q, page_params, serialize_fn=lambda c: c.to_dict(with_user=is_admin)))


@camera_bp.get('/<int:camera_id>')
@login_required
def get_one(camera_id, current_user_id):
    _, is_admin = get_user_and_role(current_user_id)
    cam = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id).first()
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
    cam = Camera(
        name=name,
        location=location,
        rtsp_url=(data.get('rtspUrl') or data.get('rtsp_url') or '').strip() or None,
        is_simulated=bool(data.get('isSimulated') or data.get('is_simulated')),
        simulated_video_path=(data.get('simulatedVideoPath') or data.get('simulated_video_path') or '').strip() or None,
        longitude=_parse_float(data.get('longitude')),
        latitude=_parse_float(data.get('latitude')),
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
    _, is_admin = get_user_and_role(current_user_id)
    cam = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == int(cid)).first()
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
        cam.longitude = _parse_float(data.get('longitude'))
    if 'latitude' in data:
        cam.latitude = _parse_float(data.get('latitude'))
    db.session.commit()
    return success()


@camera_bp.delete('/<int:camera_id>')
@login_required
def delete(camera_id, current_user_id):
    _, is_admin = get_user_and_role(current_user_id)
    cam = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id).first()
    if not cam:
        return fail('摄像头不存在', 404)
    db.session.delete(cam)
    db.session.commit()
    return success()


@camera_bp.put('/<int:camera_id>/status')
@login_required
def update_status(camera_id, current_user_id):
    _, is_admin = get_user_and_role(current_user_id)
    cam = _camera_query_scope(current_user_id, is_admin).filter(Camera.id == camera_id).first()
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
    _, is_admin = get_user_and_role(current_user_id)
    cams = _camera_query_scope(current_user_id, is_admin).all()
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
