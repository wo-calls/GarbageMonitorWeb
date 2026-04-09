# -*- coding: utf-8 -*-
import base64
import uuid
from pathlib import Path
from datetime import datetime
from flask import Blueprint, request, current_app
from extensions import db
from sqlalchemy import or_
from models import Camera, DetectionRecord, User, Notification
from utils.response import success, fail
from utils.jwt_utils import login_required

detection_bp = Blueprint('detection', __name__, url_prefix='')


def _record_query_scope(current_user_id, is_admin):
    """可见的检测记录：管理员看全部，普通用户看自己的摄像头记录 + 通知分配的记录"""
    q = DetectionRecord.query.join(Camera)
    if not is_admin:
        notified_ids_sq = (
            db.session.query(Notification.detection_record_id)
            .filter(
                Notification.user_id == current_user_id,
                Notification.detection_record_id.isnot(None),
            )
            .subquery()
        )
        q = q.filter(
            or_(
                Camera.user_id == current_user_id,
                DetectionRecord.id.in_(db.session.query(notified_ids_sq)),
            )
        )
    return q


def _save_base64_image(base64_str, subdir):
    if not base64_str:
        return None
    try:
        if ',' in base64_str:
            base64_str = base64_str.split(',', 1)[1]
        data = base64.b64decode(base64_str)
    except Exception:
        return None
    upload_root = Path(current_app.config['UPLOAD_FOLDER'])
    folder = upload_root / subdir
    folder.mkdir(parents=True, exist_ok=True)
    ext = 'jpg'
    name = f'{uuid.uuid4().hex}.{ext}'
    path = folder / name
    path.write_bytes(data)
    return f'/api/static/{subdir}/{name}'


@detection_bp.get('/record/page')
@login_required
def page(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    params = request.args
    
    notified_only = params.get('notifiedOnly') == 'true'
    
    if notified_only and not is_admin:
        notified_ids_sq = (
            db.session.query(Notification.detection_record_id)
            .filter(
                Notification.user_id == current_user_id,
                Notification.detection_record_id.isnot(None),
            )
            .subquery()
        )
        q = DetectionRecord.query.join(Camera).filter(
            DetectionRecord.id.in_(db.session.query(notified_ids_sq))
        )
    else:
        q = _record_query_scope(current_user_id, is_admin)
    
    current = max(1, int(params.get('current', 1)))
    size = min(10000, max(1, int(params.get('size', 10))))
    if params.get('cameraId'):
        q = q.filter(DetectionRecord.camera_id == int(params.get('cameraId')))
    if params.get('startTime'):
        q = q.filter(DetectionRecord.detection_time >= params.get('startTime'))
    if params.get('endTime'):
        q = q.filter(DetectionRecord.detection_time <= params.get('endTime'))
    if params.get('processed') is not None and params.get('processed') != '':
        q = q.filter(DetectionRecord.processed == int(params.get('processed')))
    total = q.count()
    items = q.order_by(DetectionRecord.id.desc()).offset((current - 1) * size).limit(size).all()
    records = [r.to_dict(r.camera.name if r.camera else None) for r in items]
    pages = (total + size - 1) // size if size else 0
    return success({
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    })


@detection_bp.get('/record/<int:record_id>')
@login_required
def get_one(record_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _record_query_scope(current_user_id, is_admin).filter(DetectionRecord.id == record_id)
    r = q.first()
    if not r:
        return fail('记录不存在', 404)
    return success(r.to_dict(r.camera.name if r.camera else None))


@detection_bp.post('/record')
@login_required
def add(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    data = request.get_json() or {}
    camera_id = data.get('cameraId')
    if not camera_id:
        return fail('缺少摄像头ID')
    camera_id = int(camera_id)
    cam = Camera.query.filter_by(id=camera_id).first()
    if not cam:
        return fail('摄像头不存在', 404)
    if not is_admin and cam.user_id != current_user_id:
        return fail('无权限', 403)
    image_base64 = data.get('imageBase64')
    detection_result = data.get('detectionResult') or data.get('detection_result') or '{}'
    if isinstance(detection_result, dict):
        import json
        detection_result = json.dumps(detection_result, ensure_ascii=False)
    detection_time = data.get('detectionTime') or data.get('detection_time')
    if detection_time:
        try:
            dt = datetime.fromisoformat(detection_time.replace('Z', '+00:00'))
            if dt.tzinfo is not None:
                dt = dt.astimezone().replace(tzinfo=None)
            detection_time = dt
        except Exception:
            detection_time = datetime.now()
    else:
        detection_time = datetime.now()

    image_url = ''
    if image_base64:
        image_url = _save_base64_image(image_base64, current_app.config['UPLOAD_DETECTION'])
        if not image_url:
            image_url = ''
    if not image_url and not detection_result:
        return fail('请提供检测图片或检测结果')

    rec = DetectionRecord(
        camera_id=camera_id,
        image_url=image_url,
        detection_time=detection_time,
        detection_result=detection_result,
        processed=0,
    )
    db.session.add(rec)
    db.session.commit()
    return success({'id': rec.id})


@detection_bp.put('/record/<int:record_id>/process')
@login_required
def update_process_status(record_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _record_query_scope(current_user_id, is_admin).filter(DetectionRecord.id == record_id)
    r = q.first()
    if not r:
        return fail('记录不存在', 404)
    processed = request.args.get('processed')
    if processed is None:
        return fail('缺少 processed 参数')
    processed = int(processed)
    if processed not in (0, 1):
        return fail('processed 只能为 0 或 1')
    r.processed = processed
    r.processed_time = datetime.now() if processed == 1 else None
    Notification.query.filter(Notification.detection_record_id == record_id).update(
        {'record_id': int(processed)},
        synchronize_session=False,
    )
    db.session.commit()
    return success(True)


@detection_bp.put('/record/process')
@login_required
def process_record(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    data = request.get_json() or {}
    rid = data.get('id')
    if not rid:
        return fail('缺少记录ID')
    q = _record_query_scope(current_user_id, is_admin).filter(DetectionRecord.id == int(rid))
    r = q.first()
    if not r:
        return fail('记录不存在', 404)
    r.processed = int(data.get('processed', 1))
    r.processed_content = (data.get('processContent') or data.get('process_content') or '').strip() or None
    process_image_b64 = data.get('processImageBase64') or data.get('process_image_base64')
    if process_image_b64:
        url = _save_base64_image(process_image_b64, current_app.config['UPLOAD_DETECTION'])
        if url:
            r.processed_image = url
    r.processed_time = datetime.now()
    Notification.query.filter(Notification.detection_record_id == r.id).update(
        {'record_id': int(r.processed)},
        synchronize_session=False,
    )
    db.session.commit()
    return success(True)


@detection_bp.delete('/record/clear-all')
@login_required
def clear_all(current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    # 先查出有权限的记录 id，再按 id 删除（避免 JOIN DELETE 与 MySQL 同表子查询限制）
    ids_subq = _record_query_scope(current_user_id, is_admin).with_entities(DetectionRecord.id)
    ids_list = [r[0] for r in ids_subq.all()]
    if ids_list:
        DetectionRecord.query.filter(DetectionRecord.id.in_(ids_list)).delete(synchronize_session=False)
    db.session.commit()
    return success(True)


@detection_bp.delete('/record/batch')
@login_required
def batch_delete(current_user_id):
    ids = request.get_json(silent=True) if request.is_json else None
    if not isinstance(ids, list) or not ids:
        return fail('请提供要删除的记录ID列表')
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    id_list = [int(i) for i in ids]
    # 先查出有权限且 id 在列表中的记录 id，再按 id 删除
    ids_subq = _record_query_scope(current_user_id, is_admin).filter(
        DetectionRecord.id.in_(id_list)
    ).with_entities(DetectionRecord.id)
    ids_to_delete = [r[0] for r in ids_subq.all()]
    if ids_to_delete:
        DetectionRecord.query.filter(DetectionRecord.id.in_(ids_to_delete)).delete(synchronize_session=False)
    db.session.commit()
    return success(True)


@detection_bp.delete('/record/<int:record_id>')
@login_required
def delete_one(record_id, current_user_id):
    user = db.session.get(User, current_user_id)
    is_admin = user and user.role == 1
    q = _record_query_scope(current_user_id, is_admin).filter(DetectionRecord.id == record_id)
    r = q.first()
    if not r:
        return fail('记录不存在', 404)
    db.session.delete(r)
    db.session.commit()
    return success(True)
