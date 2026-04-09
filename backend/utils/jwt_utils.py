# -*- coding: utf-8 -*-
import jwt
from datetime import datetime, timedelta
from flask import request
from functools import wraps


def create_token(user_id, secret_key, expires_delta=None):
    if expires_delta is None:
        expires_delta = timedelta(seconds=7 * 86400)
    payload = {
        'sub': user_id,
        'exp': datetime.utcnow() + expires_delta,
        'iat': datetime.utcnow(),
    }
    return jwt.encode(payload, secret_key, algorithm='HS256')


def decode_token(token, secret_key):
    try:
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return payload.get('sub')
    except Exception:
        return None


def get_token_from_request():
    auth = request.headers.get('Authorization')
    if auth and auth.startswith('Bearer '):
        return auth[7:].strip()
    return None


def login_required(f):
    """需要登录；将 current_user_id 注入 kwargs"""
    @wraps(f)
    def decorated(*args, **kwargs):
        from flask import current_app
        token = get_token_from_request()
        if not token:
            from utils.response import unauthorized
            return unauthorized()
        user_id = decode_token(token, current_app.config['JWT_SECRET_KEY'])
        if user_id is None:
            from utils.response import unauthorized
            return unauthorized('登录已过期，请重新登录')
        kwargs['current_user_id'] = int(user_id)
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """需要管理员；在 login_required 之后使用，需传入 current_user"""
    @wraps(f)
    def decorated(*args, **kwargs):
        from extensions import db
        from models import User
        current_user_id = kwargs.get('current_user_id')
        if not current_user_id:
            from utils.response import unauthorized
            return unauthorized()
        user = db.session.get(User, current_user_id)
        if not user or user.role != 1:
            from utils.response import fail
            return fail('需要管理员权限', 403)
        kwargs['current_user'] = user
        return f(*args, **kwargs)
    return decorated
