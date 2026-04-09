# -*- coding: utf-8 -*-
from datetime import datetime
from flask import Blueprint, request
from extensions import db
from models import Notification, User
from utils.response import success, fail
from utils.jwt_utils import login_required

notification_bp = Blueprint('notification', __name__, url_prefix='')


@notification_bp.post('/send')
@login_required
def send(current_user_id):
    """Web 端发送通知给指定接收人列表"""
    data = request.get_json() or {}
    recipient_ids = data.get('recipientIds') or []
    ntype = (data.get('type') or 'detection').strip()
    # summary 字段语义调整为“检测类型”
    summary = (data.get('summary') or '').strip() or None
    camera_name = (data.get('cameraName') or '').strip() or None
    camera_location = (data.get('cameraLocation') or '').strip() or None
    # 关联检测记录：优先 detectionRecordId，兼容旧字段 recordId（且仅在大整数时视为检测记录 id）
    raw_dr = data.get('detectionRecordId', data.get('recordId'))
    detection_record_id = None
    if raw_dr is not None and raw_dr != '':
        try:
            v = int(raw_dr)
            # POST 的 recordId/detectionRecordId 表示检测记录主键（正整数）
            if v >= 1:
                detection_record_id = v
        except (TypeError, ValueError):
            pass

    if not recipient_ids:
        return fail('请指定接收人')
    if not summary:
        return fail('检测类型不能为空')

    created = []
    for uid in recipient_ids:
        uid = int(uid)
        n = Notification(
            user_id=uid,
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
    """获取当前用户的通知列表（分页）"""
    params = request.args
    current = max(1, int(params.get('current', 1)))
    size = min(100, max(1, int(params.get('size', 10))))

    q = Notification.query.filter(Notification.user_id == current_user_id)

    if params.get('type'):
        q = q.filter(Notification.type == params.get('type'))
    if params.get('isRead') is not None and params.get('isRead') != '':
        q = q.filter(Notification.is_read == int(params.get('isRead')))

    total = q.count()
    items = q.order_by(Notification.id.desc()).offset((current - 1) * size).limit(size).all()
    records = [n.to_dict() for n in items]
    pages = (total + size - 1) // size if size else 0
    return success({
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    })


@notification_bp.get('/unread-count')
@login_required
def unread_count(current_user_id):
    """获取未读通知数量"""
    count = Notification.query.filter(
        Notification.user_id == current_user_id,
        Notification.is_read == 0
    ).count()
    return success({'count': count})


@notification_bp.put('/<int:nid>/read')
@login_required
def mark_read(nid, current_user_id):
    """标记单条通知为已读"""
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
    """标记当前用户所有通知为已读"""
    Notification.query.filter(
        Notification.user_id == current_user_id,
        Notification.is_read == 0
    ).update({'is_read': 1}, synchronize_session=False)
    db.session.commit()
    return success(True)


@notification_bp.delete('/history/clear')
@login_required
def clear_sent_history(current_user_id):
    """清空当前用户在 Web 端的发送记录：删除 sender_id 为本人的所有通知行（各接收人侧对应条目一并删除）。"""
    deleted = (
        Notification.query.filter(Notification.sender_id == current_user_id)
        .delete(synchronize_session=False)
    )
    db.session.commit()
    return success({'deleted': deleted}, msg='已清空发送记录')


@notification_bp.get('/history')
@login_required
def history(current_user_id):
    """获取发送历史（发送人维度，用于 Web 端查看自己发送的记录）"""
    params = request.args
    current = max(1, int(params.get('current', 1)))
    size = min(100, max(1, int(params.get('size', 10))))

    # 按发送人 + 创建时间分组，取不同的通知批次
    q = Notification.query.filter(Notification.sender_id == current_user_id)

    total = q.count()
    items = q.order_by(Notification.id.desc()).offset((current - 1) * size).limit(size).all()
    records = [n.to_dict() for n in items]
    pages = (total + size - 1) // size if size else 0
    return success({
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    })
