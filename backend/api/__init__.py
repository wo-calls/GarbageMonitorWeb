# -*- coding: utf-8 -*-
from .user import user_bp
from .camera import camera_bp
from .detection import detection_bp
from .admin import admin_bp
from .file_api import file_bp
from .notification import notification_bp

__all__ = ['user_bp', 'camera_bp', 'detection_bp', 'admin_bp', 'file_bp', 'notification_bp']
