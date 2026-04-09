# -*- coding: utf-8 -*-
from pathlib import Path
from flask import Flask, send_from_directory, request, make_response
from config import Config
from extensions import init_extensions
from config import init_upload_dirs


def create_app(config_class=None):
    app = Flask(__name__)
    app.config.from_object(config_class or Config)
    init_upload_dirs(app.config)
    init_extensions(app)

    # 显式处理 CORS 预检（OPTIONS），避免 405
    @app.before_request
    def handle_options():
        if request.method == 'OPTIONS':
            resp = make_response('', 200)
            resp.headers['Access-Control-Allow-Origin'] = request.headers.get('Origin') or 'http://localhost:3000'
            resp.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
            resp.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, Accept, X-Requested-With'
            resp.headers['Access-Control-Allow-Credentials'] = 'true'
            resp.headers['Access-Control-Max-Age'] = '86400'
            return resp

    # 静态文件：上传的图片等，供 /api/static/<subdir>/<filename> 访问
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

    from extensions import db
    with app.app_context():
        import models  # noqa: F401 – ensure all models are loaded before create_all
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

    # 开发时打印路由，便于排查 404
    if app.debug:
        with app.app_context():
            for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
                if rule.rule.startswith('/api'):
                    print(' ', rule.rule, ' ', rule.methods - {'HEAD', 'OPTIONS'})

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
