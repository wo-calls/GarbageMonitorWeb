# -*- coding: utf-8 -*-
"""通用分页工具"""
from typing import Any, Dict, List


def parse_page_params(args, default_size: int = 10, max_size: int = 100) -> Dict[str, int]:
    """从请求参数解析分页参数。"""
    current = max(1, int(args.get('current', 1)))
    size = min(max_size, max(1, int(args.get('size', default_size))))
    return {'current': current, 'size': size}


def paginate(query, page_params: Dict[str, int], serialize_fn=None) -> Dict[str, Any]:
    """
    对 SQLAlchemy query 执行分页查询，返回标准分页结果。
    serialize_fn: 可选的序列化函数，默认调用 to_dict()。
    """
    current = page_params['current']
    size = page_params['size']
    total = query.count()
    items = query.offset((current - 1) * size).limit(size).all()
    records = [serialize_fn(item) if serialize_fn else item.to_dict() for item in items]
    pages = (total + size - 1) // size if size else 0
    return {
        'records': records,
        'total': total,
        'size': size,
        'current': current,
        'pages': pages,
    }
