# -*- coding: utf-8 -*-
from datetime import datetime
from extensions import db


class Camera(db.Model):
    __tablename__ = 'camera'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, comment='摄像头名称')
    location = db.Column(db.String(255), nullable=False, comment='位置描述')
    rtsp_url = db.Column(db.String(500), comment='RTSP流地址')
    is_simulated = db.Column(db.Boolean, nullable=False, default=False, comment='是否模拟摄像头')
    simulated_video_path = db.Column(db.String(500), comment='模拟摄像头视频路径，相对 algo 目录或绝对路径')
    longitude = db.Column(db.Numeric(10, 7), comment='经度')
    latitude = db.Column(db.Numeric(10, 7), comment='纬度')
    status = db.Column(db.Integer, nullable=False, default=1, comment='状态:0-离线,1-在线')
    user_id = db.Column(db.BigInteger, db.ForeignKey('user.id'), nullable=False, comment='用户ID')
    created_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    user = db.relationship('User', backref=db.backref('cameras', lazy='dynamic'))

    def to_dict(self, with_user=False):
        d = {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'rtspUrl': self.rtsp_url,
            'isSimulated': bool(self.is_simulated),
            'simulatedVideoPath': self.simulated_video_path,
            'userId': self.user_id,
            'status': self.status,
            'longitude': float(self.longitude) if self.longitude is not None else None,
            'latitude': float(self.latitude) if self.latitude is not None else None,
            'createTime': self.created_time.isoformat() if self.created_time else None,
            'updateTime': self.updated_time.isoformat() if self.updated_time else None,
        }
        if with_user and self.user:
            d['userName'] = self.user.username
            d['userRealName'] = self.user.real_name
        return d
