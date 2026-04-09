# -*- coding: utf-8 -*-
"""
垃圾分类接口：单张/批量分类。
图片从主后端 /api/static/<bucket>/<key> 拉取，分类使用 config.WEIGHTS_CLS 模型（可选）。
"""
import logging
import re
from typing import Optional, Tuple

from flask import Blueprint, request

from constants import DEFAULT_CLASSES
from utils.http_client import fetch_image_bytes
from utils.backend_api import fetch_record
from utils.model import predict_from_bytes
from utils.response import success, error

logger = logging.getLogger(__name__)

classify_bp = Blueprint('classify', __name__, url_prefix='')


def _parse_image_url(image_url: str) -> Tuple[Optional[str], Optional[str]]:
    """从 image_url 如 /api/static/detection/xxx.jpg 解析出 (bucket, key)"""
    if not image_url:
        return None, None
    m = re.match(r'^/api/static/([^/]+)/(.+)$', image_url.strip())
    if m:
        return m.group(1), m.group(2)
    return None, None


def _get_authorization() -> Optional[str]:
    """从当前请求中提取 Authorization 头。"""
    return request.headers.get('Authorization')


def _classify_single(bucket: str, key: str, authorization: str = None) -> dict:
    """对单张图片执行分类，返回统一格式的结果字典。"""
    image_info = {'bucket': bucket, 'key': key}
    try:
        raw = fetch_image_bytes(bucket, key, authorization=authorization)
        class_id, class_name, confidence, category = predict_from_bytes(raw)
        return {
            'image_info': image_info,
            'success': True,
            'class_id': class_id,
            'class_name': class_name,
            'confidence': round(confidence, 4) if confidence is not None else None,
            'category': category,
        }
    except Exception as e:
        logger.warning('分类失败: %s', e)
        return {
            'image_info': image_info,
            'success': False,
            'error': str(e),
        }


@classify_bp.get('/classify-classes')
def get_classify_classes():
    """返回 class_id -> 类别名称 映射"""
    return success(data={str(k): v for k, v in DEFAULT_CLASSES.items()})


@classify_bp.post('/classify-garbage')
def classify_garbage():
    """
    请求体: { record_id, images: [{ bucket, key }] }
    返回: { classification_results, success_count, total_count }
    """
    data = request.get_json() or {}
    images = data.get('images') or []
    if not images:
        return error(msg='缺少 images')

    auth = _get_authorization()
    results = []
    success_count = 0
    for img in images:
        bucket = img.get('bucket') or ''
        key = img.get('key') or ''
        if not key and isinstance(img.get('image_url'), str):
            bucket, key = _parse_image_url(img.get('image_url'))
        result = _classify_single(bucket, key, authorization=auth)
        if result['success']:
            success_count += 1
        results.append(result)

    return success(data={
        'classification_results': results,
        'success_count': success_count,
        'total_count': len(images),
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
        return error(msg='缺少 record_ids')

    auth = _get_authorization()
    details = []
    total_images = 0
    success_count = 0
    for rid in record_ids:
        rec = fetch_record(int(rid), authorization=auth)
        if not rec:
            details.append({'record_id': int(rid), 'success': False, 'processed_images': 0, 'error': '记录不存在'})
            continue
        image_url = rec.get('imageUrl') or rec.get('image_url') or ''
        bucket, key = _parse_image_url(image_url)
        if not key:
            details.append({'record_id': int(rid), 'success': False, 'processed_images': 0, 'error': '无图片'})
            continue
        total_images += 1
        result = _classify_single(bucket, key, authorization=auth)
        detail = {
            'record_id': int(rid),
            'success': result['success'],
            'processed_images': 1,
        }
        if result['success']:
            detail.update({
                'class_id': result['class_id'],
                'class_name': result['class_name'],
                'confidence': result['confidence'],
                'category': result['category'],
            })
            success_count += 1
        else:
            detail['error'] = result.get('error', '分类失败')
        details.append(detail)

    return success(data={
        'total_records': len(record_ids),
        'processed_records': len(details),
        'total_images': total_images,
        'success_count': success_count,
        'failed_count': total_images - success_count,
        'details': details,
    })
