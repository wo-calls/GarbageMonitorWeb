# -*- coding: utf-8 -*-
"""
分析接口：摄像头维度统计、销售预测。
从主后端拉取检测记录，解析 detection_result 聚合统计；预测为规则摘要。
"""
import json
from collections import defaultdict
from flask import Blueprint, request, jsonify

from config import DEFAULT_CLASSES
from utils.backend_api import fetch_records

analysis_bp = Blueprint('analysis', __name__, url_prefix='')


def _aggregate_records(records):
    """
    从 records 中解析 detection_result，聚合四大类数量及分类详情。
    detection_result 可能为 JSON 字符串，格式不统一，这里做兼容。
    """
    total_objects = 0
    by_category = defaultdict(lambda: {'count': 0, 'conf_sum': 0.0, 'n': 0})
    category_map = {
        '可回收物': 'recyclable_waste',
        '有害垃圾': 'hazardous_waste',
        '厨余垃圾': 'kitchen_waste',
        '其他垃圾': 'other_waste',
    }
    for r in records:
        raw = r.get('detectionResult') or r.get('detection_result') or '{}'
        if isinstance(raw, dict):
            objs = raw.get('objects') or raw.get('detections') or []
        else:
            try:
                obj = json.loads(raw) if isinstance(raw, str) else raw
                objs = obj.get('objects') or obj.get('detections') or []
            except json.JSONDecodeError as e:
                print(f"JSON解析失败: {e}")
                objs = []
            except Exception as e:
                print(f"其他解析异常: {e}")
                objs = []
        for item in objs:
            total_objects += 1
            cat = (item.get('category') or item.get('class_name') or item.get('name') or '其他垃圾')
            conf = float(item.get('confidence') or item.get('conf') or 0.8)
            by_category[cat]['count'] += 1
            by_category[cat]['conf_sum'] += conf
            by_category[cat]['n'] += 1
    recyclable = sum(by_category[c]['count'] for c in ['可回收物', '可回收'])
    hazardous = sum(by_category[c]['count'] for c in ['有害垃圾', '有害'])
    kitchen = sum(by_category[c]['count'] for c in ['厨余垃圾', '厨余'])
    other = total_objects - recyclable - hazardous - kitchen
    if other < 0:
        other = 0
    detection_summary = {
        'total_objects': total_objects,
        'recyclable_waste': recyclable,
        'kitchen_waste': kitchen,
        'other_waste': other,
        'hazardous_waste': hazardous,
    }
    classification_detail = []
    for cat, v in by_category.items():
        n = v['n'] or 1
        classification_detail.append({
            'category': cat,
            'count': v['count'],
            'avg_confidence': round(v['conf_sum'] / n, 4),
        })
    return detection_summary, classification_detail


@analysis_bp.get('/camera-data/<int:camera_id>')
def camera_data(camera_id):
    """GET /analysis/camera-data/:id?days=7"""
    days = min(30, max(1, int(request.args.get('days', 7))))
    records = fetch_records(camera_id, days=days)
    detection_summary, classification_detail = _aggregate_records(records)
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {
            'detection_summary': detection_summary,
            'classification_detail': classification_detail,
            'time_range': days,
            'total_records': len(records),
            'camera_id': camera_id,
        },
    })


@analysis_bp.post('/predict-sales/<int:camera_id>')
def predict_sales(camera_id):
    """POST body: { days }，返回分析摘要与简单预测建议"""
    data = request.get_json() or {}
    days = min(30, max(1, int(data.get('days', 7))))
    records = fetch_records(camera_id, days=days)
    detection_summary, classification_detail = _aggregate_records(records)
    analysis_data = {
        'detection_summary': detection_summary,
        'classification_detail': classification_detail,
        'time_range': days,
        'total_records': len(records),
        'camera_id': camera_id,
    }
    total = detection_summary['total_objects']
    rec = detection_summary['recyclable_waste']
    kit = detection_summary['kitchen_waste']
    haz = detection_summary['hazardous_waste']
    oth = detection_summary['other_waste']
    analysis_text = f'近{days}天共检测到{total}个目标，其中可回收物{rec}、厨余垃圾{kit}、有害垃圾{haz}、其他{oth}。'
    predictions = []
    if kit > total * 0.4:
        predictions.append({'name': '厨余垃圾', 'demand': '偏高', 'reason': '厨余占比大，建议加强厨余回收与清运'})
    if rec > total * 0.3:
        predictions.append({'name': '可回收物', 'demand': '适中', 'reason': '可回收物较多，可增加回收频次'})
    if haz > 0:
        predictions.append({'name': '有害垃圾', 'demand': '需关注', 'reason': '存在有害垃圾，建议单独回收处理'})
    if not predictions:
        predictions.append({'name': '整体', 'demand': '平稳', 'reason': '当前数据量下分类分布较为均衡'})
    return jsonify({
        'code': 200,
        'msg': 'ok',
        'data': {
            'analysis': analysis_text,
            'predictions': predictions,
            'data_summary': analysis_data,
        },
    })
