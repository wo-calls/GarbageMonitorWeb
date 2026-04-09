# -*- coding: utf-8 -*-
"""统一响应格式：前端期望 { code: 200|0, msg, data }"""
from flask import jsonify


def success(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def fail(msg='请求失败', code=400):
    return jsonify({'code': code, 'msg': msg, 'data': None}), 200


def unauthorized(msg='未登录或登录已过期'):
    return jsonify({'code': 401, 'msg': msg, 'data': None}), 200
