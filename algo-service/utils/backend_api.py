# -*- coding: utf-8 -*-
"""从主后端拉取检测记录（用于分析、预测）"""
import requests
from datetime import datetime, timedelta

from utils.http_client import get_backend_headers


def fetch_record(record_id: int, backend_url: str = None):
    """拉取单条检测记录（含 image_url 等）"""
    if backend_url is None:
        from config import BACKEND_URL
        backend_url = BACKEND_URL.rstrip('/')
    url = f'{backend_url}/api/detection/record/{record_id}'
    r = requests.get(url, headers=get_backend_headers(), timeout=10)
    r.raise_for_status()
    data = r.json()
    if data.get('code') != 200:
        return None
    return data.get('data')


def fetch_records(camera_id: int, days: int = 7, backend_url: str = None):
    """
    拉取指定摄像头最近 N 天的检测记录（分页取满）。
    返回 list of dict，每项含 detection_result, detection_time 等。
    """
    if backend_url is None:
        from config import BACKEND_URL
        backend_url = BACKEND_URL.rstrip('/')
    start = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%dT00:00:00')
    end = datetime.now().strftime('%Y-%m-%dT23:59:59')
    records = []
    page = 1
    size = 100
    while True:
        url = f'{backend_url}/api/detection/record/page'
        params = {'current': page, 'size': size, 'cameraId': camera_id, 'startTime': start, 'endTime': end}
        r = requests.get(url, params=params, headers=get_backend_headers(), timeout=30)
        r.raise_for_status()
        data = r.json()
        if data.get('code') != 200:
            break
        d = data.get('data') or {}
        recs = d.get('records') or []
        records.extend(recs)
        if len(recs) < size:
            break
        page += 1
    return records
