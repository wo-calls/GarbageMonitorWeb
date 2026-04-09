# -*- coding: utf-8 -*-
"""
垃圾分类接口：单张/批量分类。
图片从主后端 /api/static/<bucket>/<key> 拉取，分类使用 config.WEIGHTS_CLS 模型（可选）。
"""
import re
from flask import Blueprint, request, jsonify

from config import DEFAULT_CLASSES
from utils.http_client import fetch_image_bytes
from utils.backend_api import fetch_record
from utils.model import predict_from_bytes

classify_bp = Blueprint('classify', __name__, url_prefix='')


def _parse_image_url(image_url: str):
    """从 image_url 如 /api/static/detection/xxx.jpg 解析出 (bucket, key)"""
    if not image_url:
        return None, None
    m = re.match(r'^/api/static/([^/]+)/(.+)$', image_url.strip())
    if m:
        return m.group(1), m.group(2)
    return None, None


@classify_bp.get('/classify-classes')
def get_classify_classes():
    """返回 class_id -> 类别名称 映射（前端用 Record<string, string>）"""
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {str(k): v for k, v in DEFAULT_CLASSES.items()},
    })


@classify_bp.post('/classify-garbage')
def classify_garbage():
    """
    请求体: { record_id, images: [{ bucket, key }] }
    返回: { classification_results, success_count, total_count }
    """
    data = request.get_json() or {}
    record_id = data.get('record_id')
    images = data.get('images') or []
    if not images:
        return jsonify({'code': 400, 'msg': '缺少 images', 'data': None}), 200
    results = []
    success_count = 0
    for img in images:
        bucket = img.get('bucket') or ''
        key = img.get('key') or ''
        if not key and isinstance(img.get('image_url'), str):
            bucket, key = _parse_image_url(img.get('image_url'))
        image_info = {'bucket': bucket, 'key': key}
        try:
            raw = fetch_image_bytes(bucket, key)
            class_id, class_name, confidence, category = predict_from_bytes(raw)
            results.append({
                'image_info': image_info,
                'success': True,
                'class_id': class_id,
                'class_name': class_name,
                'confidence': round(confidence, 4) if confidence is not None else None,
                'category': category,
            })
            success_count += 1
        except Exception as e:
            results.append({
                'image_info': image_info,
                'success': False,
                'error': str(e),
            })
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {
            'classification_results': results,
            'success_count': success_count,
            'total_count': len(images),
        },
    })


@classify_bp.post('/batch-classify-garbage')
def batch_classify_garbage():
    """
    请求体: { record_ids: number[] }
    根据 record_id 从主后端取记录中的 image_url，拉图并分类，汇总返回。
    """
    data = request.get_json() or {}
    record_ids = data.get('record_ids') or []
    if not record_ids:
        return jsonify({'code': 400, 'msg': '缺少 record_ids', 'data': None}), 200
    details = []
    total_images = 0
    success_count = 0
    for rid in record_ids:
        rec = fetch_record(int(rid))
        if not rec:
            details.append({'record_id': int(rid), 'success': False, 'processed_images': 0, 'error': '记录不存在'})
            continue
        image_url = rec.get('imageUrl') or rec.get('image_url') or ''
        bucket, key = _parse_image_url(image_url)
        if not key:
            details.append({'record_id': int(rid), 'success': False, 'processed_images': 0, 'error': '无图片'})
            continue
        total_images += 1
        try:
            raw = fetch_image_bytes(bucket, key)
            class_id, class_name, confidence, category = predict_from_bytes(raw)
            details.append({
                'record_id': int(rid),
                'success': True,
                'processed_images': 1,
                'class_id': class_id,
                'class_name': class_name,
                'confidence': round(confidence, 4) if confidence is not None else None,
                'category': category,
            })
            success_count += 1
        except Exception as e:
            details.append({
                'record_id': int(rid),
                'success': False,
                'processed_images': 1,
                'error': str(e),
            })
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {
            'total_records': len(record_ids),
            'processed_records': len(details),
            'total_images': total_images,
            'success_count': success_count,
            'failed_count': total_images - success_count,
            'details': details,
        },
    })
