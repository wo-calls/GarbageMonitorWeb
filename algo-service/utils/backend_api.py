# -*- coding: utf-8 -*-
"""从主后端拉取检测记录（用于分析、预测）"""
import logging
from datetime import datetime, timedelta
from typing import List, Optional

from utils.http_client import backend_get

logger = logging.getLogger(__name__)


def fetch_record(record_id: int, authorization: str = None) -> Optional[dict]:
    """拉取单条检测记录（含 image_url 等）"""
    try:
        data = backend_get(f'/api/detection/record/{record_id}', authorization=authorization, timeout=10)
        if data.get('code') != 200:
            logger.warning('拉取记录失败 record_id=%s: code=%s', record_id, data.get('code'))
            return None
        return data.get('data')
    except Exception as e:
        logger.error('拉取记录异常 record_id=%s: %s', record_id, e)
        return None


def fetch_records(camera_id: int, days: int = 7, authorization: str = None) -> List[dict]:
    """
    拉取指定摄像头最近 N 天的检测记录（分页取满）。
    返回 list of dict，每项含 detection_result, detection_time 等。
    """
    start = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%dT00:00:00')
    end = datetime.now().strftime('%Y-%m-%dT23:59:59')
    records: List[dict] = []
    page = 1
    size = 100
    while True:
        try:
            params = {
                'current': page,
                'size': size,
                'cameraId': camera_id,
                'startTime': start,
                'endTime': end,
            }
            data = backend_get('/api/detection/record/page', params=params, authorization=authorization, timeout=30)
            if data.get('code') != 200:
                logger.warning('拉取记录分页失败 camera_id=%s page=%s: code=%s', camera_id, page, data.get('code'))
                break
            d = data.get('data') or {}
            recs = d.get('records') or []
            records.extend(recs)
            if len(recs) < size:
                break
            page += 1
        except Exception as e:
            logger.error('拉取记录分页异常 camera_id=%s page=%s: %s', camera_id, page, e)
            break
    return records
