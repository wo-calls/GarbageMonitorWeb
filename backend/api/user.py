# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from flask import Blueprint, request, current_app
from extensions import db
from models import User
from utils.response import success, fail, unauthorized
from utils.jwt_utils import create_token, login_required, admin_required

user_bp = Blueprint('user', __name__, url_prefix='')


@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    if not username or not password:
        return fail('用户名和密码不能为空')
    user = User.query.filter_by(username=username).first()
    if not user:
        return fail('用户名或密码错误')
    if user.status != 1:
        return fail('账号已被禁用')
    if not user.check_password(password):
        return fail('用户名或密码错误')
    token = create_token(
        user.id,
        current_app.config['JWT_SECRET_KEY'],
        expires_delta=timedelta(seconds=current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    )
    return success({
        'userInfo': user.to_dict(),
        'token': token if isinstance(token, str) else token.decode('utf-8'),
    })


@user_bp.post('/register')
def register():
    data = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    real_name = (data.get('realName') or data.get('real_name') or '').strip()
    phone = (data.get('phone') or '').strip() or None
    email = (data.get('email') or '').strip() or None
    if not username or len(username) < 2:
        return fail('用户名至少2个字符')
    if not password or len(password) < 6:
        return fail('密码至少6个字符')
    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')
    user = User(
        username=username,
        real_name=real_name or username,
        phone=phone,
        email=email,
        role=0,
        status=1,
    )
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
    if 'realName' in data:
        user.real_name = (data.get('realName') or '').strip() or user.real_name
    if 'real_name' in data:
        user.real_name = (data.get('real_name') or '').strip() or user.real_name
    if 'phone' in data:
        user.phone = (data.get('phone') or '').strip() or None
    if 'email' in data:
        user.email = (data.get('email') or '').strip() or None
    if 'avatar' in data:
        user.avatar = (data.get('avatar') or '').strip() or None
    if 'avatarUrl' in data:
        user.avatar = (data.get('avatarUrl') or '').strip() or user.avatar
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


# ---------- 管理员：用户列表、增删改、重置密码、状态 ----------
@user_bp.get('/page')
@login_required
@admin_required
def page(current_user_id, current_user):
    params = request.args
    current = max(1, int(params.get('current', 1)))
    size = min(100, max(1, int(params.get('size', 10))))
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
    # 创建时间范围：createTimeStart / createTimeEnd (YYYY-MM-DD)
    create_start = params.get('createTimeStart')
    create_end = params.get('createTimeEnd')
    if create_start:
        try:
            start_dt = datetime.strptime(create_start, '%Y-%m-%d')
            q = q.filter(User.created_time >= start_dt)
        except ValueError:
            pass
    if create_end:
        try:
            end_dt = datetime.strptime(create_end, '%Y-%m-%d')
            end_dt = end_dt + timedelta(days=1)
            q = q.filter(User.created_time < end_dt)
        except ValueError:
            pass
    total = q.count()
    items = q.order_by(User.id.desc()).offset((current - 1) * size).limit(size).all()
    records = [u.to_dict() for u in items]
    pages = (total + size - 1) // size if size else 0
    return success({
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    })


@user_bp.get('/<int:user_id>')
@login_required
@admin_required
def get_user(user_id, current_user_id, current_user):
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    return success(user.to_dict())


@user_bp.post('')
@login_required
@admin_required
def add_user(current_user_id, current_user):
    data = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    real_name = (data.get('realName') or data.get('real_name') or '').strip()
    phone = (data.get('phone') or '').strip() or None
    email = (data.get('email') or '').strip() or None
    role = int(data.get('role', 0))
    status = int(data.get('status', 1))
    if not username or len(username) < 2:
        return fail('用户名至少2个字符')
    if not password or len(password) < 6:
        return fail('密码至少6个字符')
    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')
    user = User(
        username=username,
        real_name=real_name or username,
        phone=phone,
        email=email,
        role=role,
        status=status,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(user.id)


@user_bp.put('')
@login_required
@admin_required
def update_user(current_user_id, current_user):
    data = request.get_json() or {}
    uid = data.get('id')
    if not uid:
        return fail('缺少用户ID')
    user = db.session.get(User, int(uid))
    if not user:
        return fail('用户不存在', 404)
    if 'realName' in data:
        user.real_name = (data.get('realName') or '').strip()
    if 'real_name' in data:
        user.real_name = (data.get('real_name') or '').strip()
    if 'phone' in data:
        user.phone = (data.get('phone') or '').strip() or None
    if 'email' in data:
        user.email = (data.get('email') or '').strip() or None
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
@admin_required
def delete_user(user_id, current_user_id, current_user):
    if user_id == current_user.id:
        return fail('不能删除自己')
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    db.session.delete(user)
    db.session.commit()
    return success()


@user_bp.put('/<int:user_id>/reset-password')
@login_required
@admin_required
def reset_password(user_id, current_user_id, current_user):
    user = db.session.get(User, user_id)
    if not user:
        return fail('用户不存在', 404)
    default_password = '123456'
    user.set_password(default_password)
    db.session.commit()
    return success(msg='密码已重置为 123456')


@user_bp.put('/<int:user_id>/status')
@login_required
@admin_required
def update_status(user_id, current_user_id, current_user):
    if user_id == current_user.id:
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
