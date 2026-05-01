# -*- coding: utf-8 -*-
"""
健康检查API模块
提供服务的健康状态检查接口，用于监控服务运行状态。
"""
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
