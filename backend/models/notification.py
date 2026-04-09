# -*- coding: utf-8 -*-
from datetime import datetime
from extensions import db


class Notification(db.Model):
    __tablename__ = 'notification'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('user.id'), nullable=False, comment='接收人ID')
    type = db.Column(db.String(20), nullable=False, default='detection', comment='类型:detection-检测/offline-离线')
    summary = db.Column(db.String(500), comment='检测类型')
    camera_name = db.Column(db.String(100), comment='摄像头名称')
    camera_location = db.Column(db.String(255), comment='摄像头位置')
    detection_record_id = db.Column(db.BigInteger, comment='关联检测记录ID')
    # 清扫任务是否完成：0=未完成 1=已完成（与小程序「清扫任务」状态一致，随 detection 处理同步）
    record_id = db.Column(db.SmallInteger, nullable=False, default=0, comment='清扫任务是否完成 0否1是')
    is_read = db.Column(db.Integer, nullable=False, default=0, comment='0-未读,1-已读')
    sender_id = db.Column(db.BigInteger, comment='发送人ID')
    created_time = db.Column(db.DateTime, nullable=False, default=datetime.now)

    user = db.relationship('User', foreign_keys=[user_id], backref=db.backref('notifications', lazy='dynamic'))

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'type': self.type,
            'summary': self.summary,
            'cameraName': self.camera_name,
            'cameraLocation': self.camera_location,
            'detectionRecordId': self.detection_record_id,
            # recordId：清扫是否完成 0/1（历史字段名保留给小程序等客户端）
            'recordId': self.record_id,
            'isRead': self.is_read,
            'senderId': self.sender_id,
            'createTime': self.created_time.isoformat() if self.created_time else None,
        }
