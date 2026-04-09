# -*- coding: utf-8 -*-
from datetime import datetime
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'user'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='密码')
    real_name = db.Column(db.String(100), comment='真实姓名')
    phone = db.Column(db.String(20), comment='手机号')
    email = db.Column(db.String(100), comment='邮箱')
    avatar = db.Column(db.String(255), comment='头像路径或URL')
    role = db.Column(db.Integer, nullable=False, default=0, comment='角色:0-普通用户,1-管理员')
    status = db.Column(db.Integer, nullable=False, default=1, comment='状态:0-禁用,1-启用')
    created_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_time = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def to_dict(self, include_sensitive=False):
        d = {
            'id': self.id,
            'username': self.username,
            'realName': self.real_name or '',
            'phone': self.phone,
            'email': self.email,
            'role': self.role,
            'status': self.status,
            'createTime': self.created_time.isoformat() if self.created_time else None,
            'updateTime': self.updated_time.isoformat() if self.updated_time else None,
        }
        if self.avatar:
            d['avatarUrl'] = self.avatar
        return d
