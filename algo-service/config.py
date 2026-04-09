# -*- coding: utf-8 -*-
"""算法服务配置"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

# 主后端地址（拉取图片、检测记录用）
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://127.0.0.1:8080')

# 主后端 API 调用时使用的 Token（可选；若为空则从请求头转发前端带来的 Authorization）
BACKEND_TOKEN = os.environ.get('BACKEND_TOKEN', '')

# 分类模型权重路径（YOLO 分类/检测 .pt）；未设置或文件不存在时使用占位结果
WEIGHTS_CLS = os.environ.get('WEIGHTS_CLS') or str(BASE_DIR / 'models' / 'best0612.pt')

# 模拟摄像头视频路径（可写绝对路径或相对 algo-service 路径）
SIMULATED_VIDEO_PATH = os.environ.get('SIMULATED_VIDEO_PATH') or str(BASE_DIR / 'videos' / 'sample1.mp4')

# 模拟推流帧间隔（秒），默认 0.1
SIMULATED_FRAME_INTERVAL = float(os.environ.get('SIMULATED_FRAME_INTERVAL', '0.1'))

# 有检测结果时，最小写库间隔（秒），默认 5.0
SIMULATED_SAVE_RECORD_INTERVAL = float(os.environ.get('SIMULATED_SAVE_RECORD_INTERVAL', '5.0'))

# 分类/检测模型类别映射：class_id -> 中文名（与 dataset_infos.json / best0612.pt 训练标签一致，40 类）
DEFAULT_CLASSES = {
    0: '快餐盒',
    1: '污损塑料',
    2: '烟头',
    3: '牙签',
    4: '花盆',
    5: '竹筷',
    6: '剩饭剩菜',
    7: '骨头',
    8: '水果皮',
    9: '纸浆',
    10: '茶叶',
    11: '蔬菜',
    12: '蛋壳',
    13: '鱼骨',
    14: '充电宝',
    15: '包',
    16: '化妆品瓶',
    17: '玩具',
    18: '塑料碗',
    19: '塑料衣架',
    20: '纸袋',
    21: '插头电线',
    22: '旧衣物',
    23: '易拉罐',
    24: '枕头',
    25: '毛绒玩具',
    26: '洗发水瓶',
    27: '玻璃杯',
    28: '鞋子',
    29: '铁砧',
    30: '纸板箱',
    31: '调味品瓶',
    32: '酒瓶',
    33: '金属食品罐',
    34: '锅',
    35: '食用油桶',
    36: '饮料瓶',
    37: '干电池',
    38: '药膏',
    39: '过期药品',
}

# 四种垃圾大类：可回收物、有害垃圾、厨余垃圾、其他垃圾
GARBAGE_CATEGORIES = ('可回收物', '有害垃圾', '厨余垃圾', '其他垃圾')

# class_id -> 四种垃圾大类（与 DEFAULT_CLASSES 一一对应）
CLASS_TO_CATEGORY = {
    0: '其他垃圾',    # 快餐盒
    1: '其他垃圾',    # 污损塑料
    2: '其他垃圾',    # 烟头
    3: '其他垃圾',    # 牙签
    4: '其他垃圾',    # 花盆
    5: '其他垃圾',    # 竹筷
    6: '厨余垃圾',    # 剩饭剩菜
    7: '厨余垃圾',    # 骨头
    8: '厨余垃圾',    # 水果皮
    9: '可回收物',    # 纸浆
    10: '厨余垃圾',   # 茶叶
    11: '厨余垃圾',   # 蔬菜
    12: '厨余垃圾',   # 蛋壳
    13: '厨余垃圾',   # 鱼骨
    14: '有害垃圾',   # 充电宝
    15: '可回收物',   # 包
    16: '可回收物',   # 化妆品瓶
    17: '其他垃圾',   # 玩具
    18: '可回收物',   # 塑料碗
    19: '可回收物',   # 塑料衣架
    20: '可回收物',   # 纸袋
    21: '可回收物',   # 插头电线
    22: '可回收物',   # 旧衣物
    23: '可回收物',   # 易拉罐
    24: '其他垃圾',   # 枕头
    25: '其他垃圾',   # 毛绒玩具
    26: '可回收物',   # 洗发水瓶
    27: '可回收物',   # 玻璃杯
    28: '其他垃圾',   # 鞋子
    29: '可回收物',   # 铁砧
    30: '可回收物',   # 纸板箱
    31: '可回收物',   # 调味品瓶
    32: '可回收物',   # 酒瓶
    33: '可回收物',   # 金属食品罐
    34: '可回收物',   # 锅
    35: '可回收物',   # 食用油桶
    36: '可回收物',   # 饮料瓶
    37: '有害垃圾',   # 干电池
    38: '有害垃圾',   # 药膏
    39: '有害垃圾',   # 过期药品
}
