# -*- coding: utf-8 -*-
"""Flask 扩展"""
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def init_extensions(app):
    CORS(
        app,
        supports_credentials=True,
        origins=app.config.get('CORS_ORIGINS', ['http://localhost:3000']),
        methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allow_headers=['Content-Type', 'Authorization', 'Accept', 'X-Requested-With'],
        expose_headers=['Content-Type'],
    )
    db.init_app(app)
