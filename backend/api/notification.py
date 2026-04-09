# -*- coding: utf-8 -*-
"""通知接口"""
import logging

from flask import Blueprint, request

from extensions import db
from models import Notification, User
from utils.response import success, fail
from utils.jwt_utils import login_required
from utils.pagination import parse_page_params, paginate

logger = logging.getLogger(__name__)

notification_bp = Blueprint('notification', __name__, url_prefix='')


def _parse_detection_record_id(raw_dr):
    if raw_dr is None or raw_dr == '':
        return None
    try:
        v = int(raw_dr)
        return v if v >= 1 else None
    except (TypeError, ValueError):
        return None


@notification_bp.post('/send')
@login_required
def send(current_user_id):
    data = request.get_json() or {}
    recipient_ids = data.get('recipientIds') or []
    ntype = (data.get('type') or 'detection').strip()
    summary = (data.get('summary') or '').strip() or None
    camera_name = (data.get('cameraName') or '').strip() or None
    camera_location = (data.get('cameraLocation') or '').strip() or None
    raw_dr = data.get('detectionRecordId', data.get('recordId'))
    detection_record_id = _parse_detection_record_id(raw_dr)

    if not recipient_ids:
        return fail('请指定接收人')
    if not summary:
        return fail('检测类型不能为空')

    created = []
    for uid in recipient_ids:
        n = Notification(
            user_id=int(uid),
            type=ntype,
            summary=summary,
            camera_name=camera_name,
            camera_location=camera_location,
            detection_record_id=detection_record_id,
            record_id=0,
            sender_id=current_user_id,
        )
        db.session.add(n)
        created.append(n)
    db.session.commit()
    return success({'count': len(created)}, msg='发送成功')


@notification_bp.get('/page')
@login_required
def page(current_user_id):
    params = request.args
    page_params = parse_page_params(params)
    q = Notification.query.filter(Notification.user_id == current_user_id)
    if params.get('type'):
        q = q.filter(Notification.type == params.get('type'))
    if params.get('isRead') is not None and params.get('isRead') != '':
        q = q.filter(Notification.is_read == int(params.get('isRead')))
    q = q.order_by(Notification.id.desc())
    return success(paginate(q, page_params))


@notification_bp.get('/unread-count')
@login_required
def unread_count(current_user_id):
    count = Notification.query.filter(
        Notification.user_id == current_user_id,
        Notification.is_read == 0
    ).count()
    return success({'count': count})


@notification_bp.put('/<int:nid>/read')
@login_required
def mark_read(nid, current_user_id):
    n = Notification.query.filter(
        Notification.id == nid,
        Notification.user_id == current_user_id
    ).first()
    if not n:
        return fail('通知不存在', 404)
    n.is_read = 1
    db.session.commit()
    return success(True)


@notification_bp.put('/read-all')
@login_required
def mark_all_read(current_user_id):
    Notification.query.filter(
        Notification.user_id == current_user_id,
        Notification.is_read == 0
    ).update({'is_read': 1}, synchronize_session=False)
    db.session.commit()
    return success(True)


@notification_bp.delete('/history/clear')
@login_required
def clear_sent_history(current_user_id):
    deleted = (
        Notification.query.filter(Notification.sender_id == current_user_id)
        .delete(synchronize_session=False)
    )
    db.session.commit()
    return success({'deleted': deleted}, msg='已清空发送记录')


@notification_bp.get('/history')
@login_required
def history(current_user_id):
    params = request.args
    page_params = parse_page_params(params)
    q = Notification.query.filter(Notification.sender_id == current_user_id)
    q = q.order_by(Notification.id.desc())
    return success(paginate(q, page_params))
