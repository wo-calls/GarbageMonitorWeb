# -*- coding: utf-8 -*-
from datetime import datetime
from extensions import db


class DetectionRecord(db.Model):
    __tablename__ = 'detection_record'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    camera_id = db.Column(db.BigInteger, db.ForeignKey('camera.id'), nullable=False, comment='摄像头ID')
    image_url = db.Column(db.String(500), nullable=False, comment='检测图片URL')
    detection_time = db.Column(db.DateTime, nullable=False, comment='检测时间')
    detection_result = db.Column(db.Text, nullable=False, comment='检测结果(JSON字符串)')
    processed = db.Column(db.Integer, nullable=False, default=0, comment='处理状态:0-未处理,1-已处理')
    processed_content = db.Column(db.Text, comment='处理内容')
    processed_image = db.Column(db.String(500), comment='处理后图片')
    processed_time = db.Column(db.DateTime, comment='处理时间')
    created_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    camera = db.relationship('Camera', backref=db.backref('detection_records', lazy='dynamic'))

    def to_dict(self, camera_name=None):
        d = {
            'id': self.id,
            'cameraId': self.camera_id,
            'cameraName': camera_name or (self.camera.name if self.camera else ''),
            'imageUrl': self.image_url,
            'detectionTime': self.detection_time.isoformat() if self.detection_time else None,
            'detectionResult': self.detection_result if isinstance(self.detection_result, str) else (
                str(self.detection_result) if self.detection_result is not None else ''
            ),
            'processed': self.processed,
            'processContent': self.processed_content,
            'processImageUrl': self.processed_image,
            'processTime': self.processed_time.isoformat() if self.processed_time else None,
            'createTime': self.created_time.isoformat() if self.created_time else None,
        }
        return d
