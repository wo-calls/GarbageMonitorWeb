# -*- coding: utf-8 -*-
"""Flask 扩展"""
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def init_extensions(app):
    # 显式允许 OPTIONS（CORS 预检），避免 405 Method Not Allowed
    CORS(
        app,
        supports_credentials=True,
        origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
        methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allow_headers=['Content-Type', 'Authorization', 'Accept'],
        expose_headers=['Content-Type'],
    )
    db.init_app(app)
