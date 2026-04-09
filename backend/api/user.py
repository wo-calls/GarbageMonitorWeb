# -*- coding: utf-8 -*-
"""用户接口：登录、注册、个人信息、密码修改"""
import logging
from datetime import timedelta

from flask import Blueprint, request, current_app

from extensions import db
from models import User
from utils.response import success, fail, unauthorized
from utils.jwt_utils import create_token, login_required
from utils.pagination import parse_page_params, paginate

logger = logging.getLogger(__name__)

user_bp = Blueprint('user', __name__, url_prefix='')


def _normalize_str(value, default='') -> str:
    return (value or default).strip()


@user_bp.post('/login')
def login():
    data = request.get_json() or {}
    username = _normalize_str(data.get('username'))
    password = data.get('password') or ''
    if not username or not password:
        return fail('用户名和密码不能为空')
    user = User.query.filter_by(username=username).first()
    if not user or user.status != 1 or not user.check_password(password):
        return fail('用户名或密码错误')
    token = create_token(
        user.id,
        current_app.config['JWT_SECRET_KEY'],
        expires_delta=timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    )
    return success({'userInfo': user.to_dict(), 'token': token})


@user_bp.post('/register')
def register():
    data = request.get_json() or {}
    username = _normalize_str(data.get('username'))
    password = data.get('password') or ''
    real_name = _normalize_str(data.get('realName') or data.get('real_name')) or username
    phone = _normalize_str(data.get('phone')) or None
    email = _normalize_str(data.get('email')) or None
    if not username or len(username) < 2:
        return fail('用户名至少2个字符')
    if not password or len(password) < 6:
        return fail('密码至少6个字符')
    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')
    user = User(username=username, real_name=real_name, phone=phone, email=email, role=0, status=1)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(msg='注册成功')


@user_bp.post('/logout')
def logout():
    return success(msg='已退出')


@user_bp.get('/profile')
@login_required
def profile(current_user_id):
    user = db.session.get(User, current_user_id)
    if not user:
        return unauthorized()
    return success(user.to_dict())


@user_bp.put('/profile')
@login_required
def update_profile(current_user_id):
    user = db.session.get(User, current_user_id)
    if not user:
        return unauthorized()
    data = request.get_json() or {}
    if 'realName' in data or 'real_name' in data:
        user.real_name = _normalize_str(data.get('realName') or data.get('real_name')) or user.real_name
    if 'phone' in data:
        user.phone = _normalize_str(data.get('phone')) or None
    if 'email' in data:
        user.email = _normalize_str(data.get('email')) or None
    if 'avatar' in data:
        user.avatar = _normalize_str(data.get('avatar')) or None
    if 'avatarUrl' in data:
        user.avatar = _normalize_str(data.get('avatarUrl')) or user.avatar
    db.session.commit()
    return success(user.to_dict())


@user_bp.post('/password')
@login_required
def update_password(current_user_id):
    user = db.session.get(User, current_user_id)
    if not user:
        return unauthorized()
    data = request.get_json() or {}
    old_password = data.get('oldPassword') or data.get('old_password') or ''
    new_password = data.get('newPassword') or data.get('new_password') or ''
    if not old_password or not new_password:
        return fail('原密码和新密码不能为空')
    if not user.check_password(old_password):
        return fail('原密码错误')
    if len(new_password) < 6:
        return fail('新密码至少6个字符')
    user.set_password(new_password)
    db.session.commit()
    return success(msg='密码已修改')


@user_bp.get('/page')
@login_required
def page(current_user_id):
    from utils.jwt_utils import admin_required
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    return _admin_user_page()


def _admin_user_page():
    params = request.args
    page_params = parse_page_params(params)
    q = User.query
    if params.get('username'):
        q = q.filter(User.username.like(f'%{params.get("username")}%'))
    if params.get('realName'):
        q = q.filter(User.real_name.like(f'%{params.get("realName")}%'))
    if params.get('phone'):
        q = q.filter(User.phone.like(f'%{params.get("phone")}%'))
    if params.get('email'):
        q = q.filter(User.email.like(f'%{params.get("email")}%'))
    if params.get('role') is not None and params.get('role') != '':
        q = q.filter(User.role == int(params.get('role')))
    if params.get('status') is not None and params.get('status') != '':
        q = q.filter(User.status == int(params.get('status')))
    from datetime import datetime
    create_start = params.get('createTimeStart')
    create_end = params.get('createTimeEnd')
    if create_start:
        try:
            q = q.filter(User.created_time >= datetime.strptime(create_start, '%Y-%m-%d'))
        except ValueError:
            pass
    if create_end:
        try:
            end_dt = datetime.strptime(create_end, '%Y-%m-%d') + timedelta(days=1)
            q = q.filter(User.created_time < end_dt)
        except ValueError:
            pass
    q = q.order_by(User.id.desc())
    return success(paginate(q, page_params))


@user_bp.get('/<int:user_id>')
@login_required
def get_user(user_id, current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    return success(user.to_dict())


@user_bp.post('')
@login_required
def add_user(current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    data = request.get_json() or {}
    username = _normalize_str(data.get('username'))
    password = _normalize_str(data.get('password'))
    real_name = _normalize_str(data.get('realName') or data.get('real_name')) or username
    phone = _normalize_str(data.get('phone')) or None
    email = _normalize_str(data.get('email')) or None
    role = int(data.get('role', 0))
    status = int(data.get('status', 1))
    if not username or len(username) < 2:
        return fail('用户名至少2个字符')
    if not password or len(password) < 6:
        return fail('密码至少6个字符')
    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')
    user = User(username=username, real_name=real_name, phone=phone, email=email, role=role, status=status)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(user.id)


@user_bp.put('')
@login_required
def update_user(current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    data = request.get_json() or {}
    uid = data.get('id')
    if not uid:
        return fail('缺少用户ID')
    user = db.session.get(User, int(uid))
    if not user:
        return fail('用户不存在', 404)
    if 'realName' in data or 'real_name' in data:
        user.real_name = _normalize_str(data.get('realName') or data.get('real_name'))
    if 'phone' in data:
        user.phone = _normalize_str(data.get('phone')) or None
    if 'email' in data:
        user.email = _normalize_str(data.get('email')) or None
    if 'role' in data:
        user.role = int(data.get('role'))
    if 'status' in data:
        user.status = int(data.get('status'))
    if data.get('password'):
        user.set_password(data.get('password'))
    db.session.commit()
    return success()


@user_bp.delete('/<int:user_id>')
@login_required
def delete_user(user_id, current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    if user_id == current_user_id:
        return fail('不能删除自己')
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    db.session.delete(user)
    db.session.commit()
    return success()


@user_bp.put('/<int:user_id>/reset-password')
@login_required
def reset_password(user_id, current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    user.set_password('123456')
    db.session.commit()
    return success(msg='密码已重置为 123456')


@user_bp.put('/<int:user_id>/status')
@login_required
def update_status(user_id, current_user_id):
    from utils.permission import is_admin_user
    if not is_admin_user(current_user_id):
        return fail('需要管理员权限', 403)
    if user_id == current_user_id:
        return fail('不能禁用自己')
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    data = request.get_json() or {}
    status = int(data.get('status', 1))
    if status not in (0, 1):
        return fail('状态值无效')
    user.status = status
    db.session.commit()
    return success()
