# -*- coding: utf-8 -*-
"""统一响应格式：前端期望 { code: 200|0, msg, data }"""
from flask import jsonify, Response
from typing import Any, Optional, Tuple


def success(data: Any = None, msg: str = 'success') -> Tuple[Response, int]:
    return jsonify({'code': 200, 'msg': msg, 'data': data}), 200


def fail(msg: str = '请求失败', code: int = 400) -> Tuple[Response, int]:
    return jsonify({'code': code, 'msg': msg, 'data': None}), 200


def unauthorized(msg: str = '未登录或登录已过期') -> Tuple[Response, int]:
    return jsonify({'code': 401, 'msg': msg, 'data': None}), 200


def not_found(msg: str = '资源不存在') -> Tuple[Response, int]:
    return jsonify({'code': 404, 'msg': msg, 'data': None}), 200


def forbidden(msg: str = '无权限') -> Tuple[Response, int]:
    return jsonify({'code': 403, 'msg': msg, 'data': None}), 200
