# 智能垃圾分类监控系统

## 概述

本项目是一个完整的垃圾分类智能监控系统，包含前端应用、业务后端、算法服务、uni-app 移动端和模型训练五个核心模块。

| 模块 | 技术栈 | 说明 |
| ------ | ------ | ------ |
| `frontend` | Vue 3 + TypeScript + Vite | 前端应用（监控管理、实时监控、可视化大屏） |
| `backend` | Flask + SQLAlchemy + MySQL | 业务后端（用户认证、设备管理、检测记录） |
| `algo-service` | Flask + WebSocket + YOLO | 算法服务（垃圾分类、实时推流、统计分析） |
| `uni-app` | uni-app + Vue3 | 移动端（清扫任务、检测记录处理） |
| `model-training` | YOLO + PyTorch | 模型训练（垃圾分类模型训练） |

## 目录结构

```text
garbage-classification-monitoring-web/
  frontend/           # 前端应用
  backend/            # 业务后端
  algo-service/       # 算法服务
  uni-app/            # uni-app 移动端
  model-training/     # 模型训练
  database.sql        # 数据库结构与示例数据
  README.md           # 项目说明
```

## 环境要求

| 环境 | 版本要求 |
| ------ | ------ |
| Node.js | 18+ |
| Python | 3.10+ |
| MySQL | 8.0+ |
| HBuilderX | 5.0+ |

## 快速开始

### 1) 创建并激活 Conda 虚拟环境

```bash
conda create -n garbage-monitor python=3.10 -y
conda activate garbage-monitor
```

### 2) 初始化数据库

```bash
mysql -u root -p < database.sql
```

PowerShell：

```powershell
Get-Content database.sql -Raw | mysql -u root -p
```

### 3) 配置环境变量

```bash
copy backend\.env.example backend\.env
copy algo-service\.env.example algo-service\.env
copy frontend\.env.example frontend\.env
```

### 4) 启动业务后端（端口 8080）

```bash
cd backend
conda activate garbage-monitor
pip install -r requirements.txt
python app.py
```

### 5) 启动算法服务（端口 5000，可选）

```bash
cd algo-service
conda activate garbage-monitor
pip install -r requirements.txt
python app.py
```

### 6) 启动前端（端口 3000）

```bash
cd frontend
conda activate garbage-monitor
npm install
npm run dev
```

### 7) 启动 uni-app 移动端

1. 打开 HBuilderX
2. 文件 → 打开目录 → 选择 `uni-app/` 文件夹
3. 点击工具栏「运行」→ 选择「运行到内置浏览器」

## 服务地址

| 服务 | 地址 | 说明 |
| ------ | ------ | ------ |
| 前端应用 | `http://localhost:3000` | Vue 3 前端页面 |
| 业务后端 | `http://localhost:8080` | Flask API 服务 |
| 算法服务 | `http://localhost:5000` | YOLO 推理 + WebSocket |
| uni-app | HBuilderX 内置浏览器 | 清扫任务处理 |

## 环境变量

### backend/.env

| 变量 | 说明 |
| ------ | ------ |
| `MYSQL_HOST` / `MYSQL_PORT` / `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_DATABASE` | MySQL 连接配置 |
| `SECRET_KEY` / `JWT_SECRET_KEY` | Flask 与 JWT 密钥 |
| `JWT_ACCESS_TOKEN_EXPIRES` | Token 有效期（秒） |
| `UPLOAD_FOLDER` | 上传文件存储目录 |

### algo-service/.env

| 变量 | 说明 |
| ------ | ------ |
| `BACKEND_URL` | 主后端地址 |
| `BACKEND_TOKEN` | 后端访问 Token（可选） |
| `WEIGHTS_CLS` | YOLO 模型权重路径 |
| `SIMULATED_VIDEO_PATH` | 模拟摄像头视频路径 |
| `SIMULATED_FRAME_INTERVAL` | 推流帧间隔（秒） |

### frontend/.env

| 变量 | 说明 |
| ------ | ------ |
| `VITE_APP_TITLE` | 页面标题 |
| `VITE_MOCK` | 是否启用 Mock 登录 |
| `VITE_API_URL` | 业务后端 API 地址 |
| `VITE_FILE_URL` | 文件服务地址 |
| `VITE_ALGO_URL` | 算法服务 API 地址 |
| `VITE_ALGO_WS_URL` | 算法服务 WebSocket 地址 |

## 功能特性

### 前端应用（frontend）

- 登录注册与权限路由
- 监控设备管理（CRUD）
- 检测记录管理（分页、处理、上传）
- 实时监控（WebSocket 推流）
- 地图监控（摄像头位置标记）
- 可视化大屏
- 管理员控制台与用户管理

### 业务后端（backend）

- 用户认证与管理（JWT）
- 摄像头管理（CRUD、状态更新）
- 检测记录管理（分页、处理、删除）
- 文件上传与访问
- 通知管理
- 管理端统计接口

### 算法服务（algo-service）

- 健康检查
- 垃圾分类（单张/批量）
- 摄像头分析与预测
- WebSocket 实时推流
- 模拟摄像头支持

### uni-app 移动端（uni-app）

- 登录注册与身份认证
- 清扫任务列表与详情
- 检测记录查看与处理
- 拍照上传清扫结果
- 个人中心与统计数据

### 模型训练（model-training）

- YOLO 垃圾分类模型训练
- 40 类垃圾识别
- 四大分类：可回收物、有害垃圾、厨余垃圾、其他垃圾

## 常见问题

- **前端无法连接后端**：确认 `backend` 已启动且 `VITE_API_URL` 配置正确
- **顶栏显示算法服务异常**：确认 `algo-service` 已启动并监听 `5000` 端口
- **上传/图片访问失败**：确认 `backend` 的 `UPLOAD_FOLDER` 可写，并已暴露 `/api/file` 与 `/api/static`
- **WebSocket 连接失败**：确认 `VITE_ALGO_WS_URL` 配置正确，算法服务已启动
- **uni-app 网络请求失败**：确认 `utils/config.js` 中的 `baseUrl` 指向正确的后端地址

## 相关文档

- [backend/README.md](backend/README.md) - 后端服务详细说明
- [frontend/README.md](frontend/README.md) - 前端应用详细说明
- [algo-service/README.md](algo-service/README.md) - 算法服务详细说明
- [uni-app/README.md](uni-app/README.md) - uni-app 移动端详细说明
- [model-training/README.md](model-training/README.md) - 模型训练详细说明
