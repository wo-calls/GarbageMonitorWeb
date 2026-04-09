# -*- coding: utf-8 -*-
from flask import Blueprint

from utils.response import success

health_bp = Blueprint('health', __name__, url_prefix='')


@health_bp.get('/health_check')
def health_check():
    return success(data={
        'status': 'ok',
        'service': 'algo-service',
        'version': '1.0',
    })
