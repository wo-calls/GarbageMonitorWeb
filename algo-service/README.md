# 算法服务（`algo-service`）

## 概述

技术栈：Flask + gevent + WebSocket + requests +（可选）ultralytics YOLO。

实现功能：健康检查、垃圾分类（单张/批量）、摄像头分析与预测、WebSocket 实时推流（支持模拟摄像头）。

## 目录结构

```text
algo-service/
  api/                 # HTTP API 蓝图
    __init__.py        # 蓝图导出
    health.py          # 健康检查接口
    classify.py        # 垃圾分类接口（单张/批量）
    analysis.py        # 摄像头分析与预测接口
  constants/           # 常量定义
    __init__.py        # 常量导出
    classes.py         # 40 类垃圾映射与四大类映射
  utils/               # 工具模块
    __init__.py        # 工具导出
    model.py           # YOLO 模型管理器（ModelManager）与推理
    backend_api.py     # 主后端数据拉取
    http_client.py     # HTTP 客户端封装（Session 复用）
    response.py        # 统一 API 响应格式
  ws/                  # WebSocket 模块
    __init__.py        # WebSocket 导出
    handler.py         # 消息路由与推流生命周期管理
    simulator.py       # 模拟摄像头推流逻辑
  models/              # 模型权重目录
    best0612.pt        # 默认 YOLO 分类权重（40 类垃圾）
  videos/              # 模拟摄像头视频目录
    sample1.mp4        # 默认模拟视频
  app.py               # 服务入口（应用工厂 + WSGI）
  config.py            # 配置（ServiceConfig dataclass）与日志初始化
  requirements.txt     # Python 依赖
  .env.example         # 环境变量模板
```

## 环境要求

- Python 3.10+

## 快速启动

### 1) 安装依赖

```bash
cd algo-service
conda activate garbage-monitor
pip install -r requirements.txt
```

### 2) 配置环境变量

```bash
copy .env.example .env
```

### 3) 启动服务

```bash
python app.py
```

默认地址：`http://localhost:5000`

说明：请先启动主后端（默认 `http://localhost:8080`）；算法服务通过主后端接口读取图片与检测记录数据。

## 环境变量

| 变量                             | 默认值                  | 说明                                                   |
| -------------------------------- | ----------------------- | ------------------------------------------------------ |
| `BACKEND_URL`                    | `http://127.0.0.1:8080` | 主后端地址（拉取图片、检测记录）                       |
| `BACKEND_TOKEN`                  | 空                      | 可选，固定主后端 Token；不填则转发前端 `Authorization` |
| `WEIGHTS_CLS`                    | `models/best0612.pt`    | YOLO 分类权重路径                                      |
| `SIMULATED_VIDEO_PATH`           | `videos/sample1.mp4`    | 模拟摄像头视频路径                                     |
| `SIMULATED_FRAME_INTERVAL`       | `0.1`                   | 模拟推流帧间隔（秒）                                   |
| `SIMULATED_SAVE_RECORD_INTERVAL` | `5.0`                   | 检测记录最小写入间隔（秒）                             |

## YOLO 模型（可选）

默认情况下，若未安装推理依赖或未找到权重，接口会返回占位结果。

启用真实推理：

1. 将权重文件放到 `algo-service/models/`（或修改 `WEIGHTS_CLS`）
2. 安装依赖：`pip install ultralytics Pillow`
3. 重启服务：`python app.py`

### 支持的垃圾类别（40 类）

| 大类     | 细分物品                                                                                                                                               |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 可回收物 | 纸浆、包、化妆品瓶、塑料碗、塑料衣架、纸袋、插头电线、旧衣物、易拉罐、洗发水瓶、玻璃杯、铁砧、纸板箱、调味品瓶、酒瓶、金属食品罐、锅、食用油桶、饮料瓶 |
| 有害垃圾 | 充电宝、干电池、药膏、过期药品                                                                                                                         |
| 厨余垃圾 | 剩饭剩菜、骨头、水果皮、茶叶、蔬菜、蛋壳、鱼骨                                                                                                         |
| 其他垃圾 | 快餐盒、污损塑料、烟头、牙签、花盆、竹筷、玩具、枕头、毛绒玩具、鞋子                                                                                   |

## 接口概览

### HTTP API

| 接口                                      | 方法 | 说明             |
| ----------------------------------------- | ---- | ---------------- |
| `/api/health/health_check`                | GET  | 健康检查         |
| `/api/classify/classify-classes`          | GET  | 获取分类类别映射 |
| `/api/classify/classify-garbage`          | POST | 单次垃圾分类     |
| `/api/classify/batch-classify-garbage`    | POST | 批量垃圾分类     |
| `/api/analysis/camera-data/<camera_id>`   | GET  | 摄像头检测统计   |
| `/api/analysis/predict-sales/<camera_id>` | POST | 预测建议         |

### WebSocket

| 消息类型           | 方向            | 说明           |
| ------------------ | --------------- | -------------- |
| `ping`             | 客户端 → 服务端 | 心跳检测       |
| `pong`             | 服务端 → 客户端 | 心跳响应       |
| `check_camera`     | 客户端 → 服务端 | 检查摄像头状态 |
| `camera_status`    | 服务端 → 客户端 | 摄像头状态响应 |
| `start_stream`     | 客户端 → 服务端 | 开始模拟推流   |
| `stop_stream`      | 客户端 → 服务端 | 停止模拟推流   |
| `detection_result` | 服务端 → 客户端 | 实时检测结果   |

## 与主后端对接

算法服务通过 HTTP 请求访问主后端接口：

| 主后端接口                       | 用途                             |
| -------------------------------- | -------------------------------- |
| `GET /api/detection/record/{id}` | 获取单条检测记录（含图片地址）   |
| `GET /api/detection/record/page` | 分页获取检测记录（用于统计分析） |
| `GET /api/static/{bucket}/{key}` | 获取图片二进制数据               |

### Token 转发机制

- 若配置了 `BACKEND_TOKEN`，则使用固定 Token
- 若未配置，则转发前端请求中的 `Authorization` 头

## 模拟摄像头推流

模拟摄像头从本地视频文件逐帧读取，使用 YOLO 检测后通过 WebSocket 推送结果：

1. 前端发送 `start_stream` 并指定 `cameraId` 和 `simulatedVideoPath`
2. 服务端从视频文件读取帧，进行 YOLO 检测
3. 检测结果通过 WebSocket 实时推送
4. 满足条件时写入检测记录到主后端

### 视频要求

- 格式：MP4（推荐 H.264 编码）
- 路径：可使用 `videos/` 目录下的视频，或指定绝对路径

## 常见问题

- **顶栏显示算法服务异常**：确认 `python app.py` 已启动且 `5000` 端口可访问
- **模拟视频无法打开**：确认文件存在，优先使用 H.264 编码 MP4
- **分类总是占位结果**：确认 `WEIGHTS_CLS` 路径正确且已安装 `ultralytics`、`Pillow`
- **WebSocket 连接失败**：确认前端 `VITE_ALGO_WS_URL` 配置正确（如 `ws://localhost:5000/ws`）

## 相关文档

- `README.md`（项目总览）
- `backend/README.md`（后端服务）
- `frontend/README.md`（前端应用）
- `miniprogram/README.md`（微信小程序）
