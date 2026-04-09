# -*- coding: utf-8 -*-
"""
统一 API 响应工具。
"""
from flask import jsonify


def success(data=None, msg='ok', code=200):
    """成功响应。"""
    return jsonify({'code': code, 'msg': msg, 'data': data})


def error(msg='请求失败', code=400, data=None, http_status=200):
    """错误响应（HTTP 200 包含业务错误码，兼容前端统一处理）。"""
    return jsonify({'code': code, 'msg': msg, 'data': data}), http_status
