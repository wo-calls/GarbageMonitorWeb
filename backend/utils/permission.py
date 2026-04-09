# -*- coding: utf-8 -*-
"""权限检查工具"""
import logging
from typing import Optional, Tuple

from extensions import db
from models import User

logger = logging.getLogger(__name__)


def get_user_and_role(current_user_id: int) -> Tuple[Optional[User], bool]:
    """获取用户对象和是否管理员。返回 (user, is_admin)。"""
    user = db.session.get(User, current_user_id)
    is_admin = user is not None and user.role == 1
    return user, is_admin


def is_admin_user(current_user_id: int) -> bool:
    """判断用户是否为管理员。"""
    _, admin = get_user_and_role(current_user_id)
    return admin
