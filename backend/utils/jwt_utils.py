# -*- coding: utf-8 -*-
"""JWT 工具与权限装饰器"""
import logging
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional

import jwt
from flask import request, current_app

logger = logging.getLogger(__name__)


def create_token(user_id: int, secret_key: str, expires_delta: timedelta = None) -> str:
    if expires_delta is None:
        expires_delta = timedelta(seconds=7 * 86400)
    payload = {
        'sub': user_id,
        'exp': datetime.utcnow() + expires_delta,
        'iat': datetime.utcnow(),
    }
    token = jwt.encode(payload, secret_key, algorithm='HS256')
    return token if isinstance(token, str) else token.decode('utf-8')


def decode_token(token: str, secret_key: str) -> Optional[int]:
    try:
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return payload.get('sub')
    except jwt.ExpiredSignatureError:
        logger.debug('Token 已过期')
        return None
    except jwt.InvalidTokenError as e:
        logger.debug('Token 无效: %s', e)
        return None


def get_token_from_request() -> Optional[str]:
    auth = request.headers.get('Authorization')
    if auth and auth.startswith('Bearer '):
        return auth[7:].strip()
    return None


def login_required(f):
    """需要登录；将 current_user_id 注入 kwargs"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = get_token_from_request()
        if not token:
            return _unauthorized_resp()
        user_id = decode_token(token, current_app.config['JWT_SECRET_KEY'])
        if user_id is None:
            return _unauthorized_resp('登录已过期，请重新登录')
        kwargs['current_user_id'] = int(user_id)
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """需要管理员；在 login_required 之后使用，需传入 current_user_id"""
    @wraps(f)
    def decorated(*args, **kwargs):
        from extensions import db
        from models import User
        current_user_id = kwargs.get('current_user_id')
        if not current_user_id:
            return _unauthorized_resp()
        user = db.session.get(User, current_user_id)
        if not user or user.role != 1:
            return _forbidden_resp('需要管理员权限')
        kwargs['current_user'] = user
        return f(*args, **kwargs)
    return decorated


def _unauthorized_resp(msg: str = '未登录或登录已过期'):
    from flask import jsonify
    return jsonify({'code': 401, 'msg': msg, 'data': None}), 200


def _forbidden_resp(msg: str = '无权限'):
    from flask import jsonify
    return jsonify({'code': 403, 'msg': msg, 'data': None}), 200
