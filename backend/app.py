# -*- coding: utf-8 -*-
"""应用工厂"""
import logging
from pathlib import Path

from flask import Flask, send_from_directory

from config import Config, init_upload_dirs
from extensions import init_extensions, db

logger = logging.getLogger(__name__)


def create_app(config_class=None):
    app = Flask(__name__)
    app.config.from_object(config_class or Config)
    init_upload_dirs(app.config)
    init_extensions(app)

    upload_folder = Path(app.config['UPLOAD_FOLDER'])

    @app.route('/api/static/<path:filepath>')
    def serve_upload(filepath):
        parts = filepath.split('/', 1)
        if len(parts) < 2:
            return '', 404
        subdir, filename = parts[0], parts[1]
        folder = upload_folder / subdir
        if not folder.is_dir() or '..' in filepath:
            return '', 404
        return send_from_directory(folder, filename)

    with app.app_context():
        import models  # noqa: F401
        db.create_all()

    from api import user_bp, admin_bp, camera_bp, detection_bp, file_bp, notification_bp
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(camera_bp, url_prefix='/api/camera')
    app.register_blueprint(detection_bp, url_prefix='/api/detection')
    app.register_blueprint(file_bp, url_prefix='/api/file')
    app.register_blueprint(notification_bp, url_prefix='/api/notification')

    @app.route('/api/health')
    def health():
        return {'code': 200, 'msg': 'ok', 'data': None}

    if app.debug:
        with app.app_context():
            for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
                if rule.rule.startswith('/api'):
                    logger.info('  %s  %s', rule.rule, rule.methods - {'HEAD', 'OPTIONS'})

    logger.info('Flask app created, upload_folder=%s', upload_folder)
    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
