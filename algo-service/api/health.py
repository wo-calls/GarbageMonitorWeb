# -*- coding: utf-8 -*-
from flask import Blueprint, jsonify

health_bp = Blueprint('health', __name__, url_prefix='')


@health_bp.get('/health_check')
def health_check():
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {
            'status': 'ok',
            'service': 'algo-service',
            'version': '1.0',
        },
    })
