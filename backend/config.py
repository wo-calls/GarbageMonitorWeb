# -*- coding: utf-8 -*-
"""应用配置"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')


class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'garbage-classification-secret-key-change-in-production'
    # MySQL
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or '127.0.0.1'
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT') or 3306)
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or ''
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'garbage_classification_db'
    SQLALCHEMY_DATABASE_URI = (
        f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'
        '?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.environ.get('SQLALCHEMY_ECHO', '0') == '1'

    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES') or 86400 * 7)  # 7 天

    # 上传目录（头像、检测图片等）
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or str(BASE_DIR / 'uploads')
    UPLOAD_AVATAR = 'avatar'
    UPLOAD_DETECTION = 'detection'
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 20MB


def init_upload_dirs(config):
    """确保上传目录存在"""
    upload_folder = config.get('UPLOAD_FOLDER') or str(BASE_DIR / 'uploads')
    for name in (config.get('UPLOAD_AVATAR', 'avatar'), config.get('UPLOAD_DETECTION', 'detection')):
        d = Path(upload_folder) / name
        d.mkdir(parents=True, exist_ok=True)
