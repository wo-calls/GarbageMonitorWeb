# 后端服务（`backend`）

## 概述

技术栈：Flask + SQLAlchemy + MySQL + JWT。

实现功能：用户认证与管理、摄像头管理、检测记录管理、文件上传与访问、通知管理、管理端统计接口。

## 目录结构

```text
backend/
  api/                  # 路由层
    __init__.py         # 蓝图导出
    user.py             # 用户接口（登录、注册、个人中心、管理员用户管理）
    camera.py           # 摄像头接口（CRUD、状态管理、地图标记）
    detection.py        # 检测记录接口（分页、处理、上传、批量删除）
    file_api.py         # 文件上传与下载接口
    admin.py            # 管理端统计接口
    notification.py     # 通知接口（发送、分页、已读、历史）
  models/               # 数据模型
    __init__.py         # 模型导出
    user.py             # 用户模型
    camera.py           # 摄像头模型
    detection_record.py # 检测记录模型
    notification.py     # 通知模型
  utils/                # 工具模块
    __init__.py         # 统一导出
    response.py         # 统一 API 响应格式（success/fail/unauthorized/not_found/forbidden）
    jwt_utils.py        # JWT 工具与认证装饰器（login_required/admin_required）
    pagination.py       # 通用分页工具（parse_page_params/paginate）
    permission.py       # 权限检查工具（get_user_and_role/is_admin_user）
    upload.py           # 文件上传与 base64 图片保存工具
  uploads/              # 本地上传目录（运行时生成）
    avatar/             # 用户头像
    detection/          # 检测图片
  app.py                # 应用入口（应用工厂模式）
  config.py             # 配置、环境变量、日志初始化
  extensions.py         # Flask 扩展初始化（SQLAlchemy、CORS）
  .env.example          # 环境变量模板
  requirements.txt      # Python 依赖
```

## 环境要求

- Python 3.10+
- MySQL 8.0+

## 快速启动

### 1) 初始化数据库（项目根目录执行）

推荐执行：

```bash
mysql -u root -p < database.sql
```

PowerShell 可使用：

```powershell
Get-Content database.sql -Raw | mysql -u root -p
```

### 2) 安装依赖

```bash
cd backend
conda activate garbage-monitor
pip install -r requirements.txt
```

### 3) 配置环境变量

```bash
copy .env.example .env
```

### 4) 启动服务

```bash
python app.py
```

默认地址：`http://localhost:8080`（API 前缀：`/api`）

## 环境变量

| 变量                       | 默认值                      | 说明                                 |
| -------------------------- | --------------------------- | ------------------------------------ |
| `MYSQL_HOST`               | `127.0.0.1`                 | MySQL 主机地址                       |
| `MYSQL_PORT`               | `3306`                      | MySQL 端口                           |
| `MYSQL_USER`               | `root`                      | MySQL 用户名                         |
| `MYSQL_PASSWORD`           | 空                          | MySQL 密码                           |
| `MYSQL_DATABASE`           | `garbage_classification_db` | 数据库名称                           |
| `SECRET_KEY`               | -                           | Flask 密钥（生产环境必须修改）       |
| `JWT_SECRET_KEY`           | 同 `SECRET_KEY`             | JWT 签名密钥                         |
| `JWT_ACCESS_TOKEN_EXPIRES` | `604800`                    | Token 有效期（秒，默认 7 天）        |
| `UPLOAD_FOLDER`            | `./uploads`                 | 上传文件存储目录                     |
| `SQLALCHEMY_ECHO`          | `0`                         | SQL 日志开关（1=开启）               |
| `LOG_LEVEL`                | `INFO`                      | 日志级别（DEBUG/INFO/WARNING/ERROR） |
| `CORS_ORIGINS`             | `http://localhost:3000`     | 允许的跨域来源（Config 中配置）      |

## 接口概览

### 用户模块（/api/user）

| 接口                   | 方法   | 说明         | 权限   |
| ---------------------- | ------ | ------------ | ------ |
| `/login`               | POST   | 用户登录     | 公开   |
| `/register`            | POST   | 用户注册     | 公开   |
| `/logout`              | POST   | 退出登录     | 公开   |
| `/profile`             | GET    | 获取个人信息 | 需登录 |
| `/profile`             | PUT    | 更新个人信息 | 需登录 |
| `/password`            | POST   | 修改密码     | 需登录 |
| `/page`                | GET    | 用户分页列表 | 管理员 |
| `/<id>`                | GET    | 获取用户详情 | 管理员 |
| ``                     | POST   | 新增用户     | 管理员 |
| ``                     | PUT    | 更新用户信息 | 管理员 |
| `/<id>`                | DELETE | 删除用户     | 管理员 |
| `/<id>/reset-password` | PUT    | 重置用户密码 | 管理员 |
| `/<id>/status`         | PUT    | 更新用户状态 | 管理员 |

### 摄像头模块（/api/camera）

| 接口           | 方法   | 说明           | 权限   |
| -------------- | ------ | -------------- | ------ |
| `/page`        | GET    | 分页查询摄像头 | 需登录 |
| `/<id>`        | GET    | 获取摄像头详情 | 需登录 |
| ``             | POST   | 创建摄像头     | 需登录 |
| ``             | PUT    | 更新摄像头     | 需登录 |
| `/<id>`        | DELETE | 删除摄像头     | 需登录 |
| `/<id>/status` | PUT    | 更新摄像头状态 | 需登录 |
| `/map`         | GET    | 获取地图标记点 | 需登录 |

### 检测记录模块（/api/detection）

| 接口                   | 方法   | 说明             | 权限   |
| ---------------------- | ------ | ---------------- | ------ |
| `/record/page`         | GET    | 分页查询检测记录 | 需登录 |
| `/record/<id>`         | GET    | 获取检测记录详情 | 需登录 |
| `/record`              | POST   | 新增检测记录     | 需登录 |
| `/record/<id>/process` | PUT    | 更新处理状态     | 需登录 |
| `/record/process`      | PUT    | 处理检测记录     | 需登录 |
| `/record/clear-all`    | DELETE | 清空检测记录     | 需登录 |
| `/record/batch`        | DELETE | 批量删除检测记录 | 需登录 |
| `/record/<id>`         | DELETE | 删除单条检测记录 | 需登录 |

### 文件模块（/api/file）

| 接口               | 方法 | 说明         | 权限   |
| ------------------ | ---- | ------------ | ------ |
| `/upload/<bucket>` | POST | 上传文件     | 需登录 |
| `/<bucket>/<key>`  | GET  | 获取上传文件 | 公开   |

### 管理端模块（/api/admin）

| 接口     | 方法 | 说明         | 权限   |
| -------- | ---- | ------------ | ------ |
| `/stats` | GET  | 获取统计数据 | 管理员 |

### 通知模块（/api/notification）

| 接口             | 方法   | 说明         | 权限   |
| ---------------- | ------ | ------------ | ------ |
| `/send`          | POST   | 发送通知     | 需登录 |
| `/page`          | GET    | 分页查询通知 | 需登录 |
| `/unread-count`  | GET    | 获取未读数量 | 需登录 |
| `/<id>/read`     | PUT    | 标记单条已读 | 需登录 |
| `/read-all`      | PUT    | 标记全部已读 | 需登录 |
| `/history/clear` | DELETE | 清空发送记录 | 需登录 |
| `/history`       | GET    | 获取发送历史 | 需登录 |

### 健康检查

| 接口          | 方法 | 说明     | 权限 |
| ------------- | ---- | -------- | ---- |
| `/api/health` | GET  | 健康检查 | 公开 |

### 静态资源（/api/static）

| 接口                   | 方法 | 说明           | 权限 |
| ---------------------- | ---- | -------------- | ---- |
| `/<subdir>/<filename>` | GET  | 获取上传的文件 | 公开 |

## 认证机制

### JWT Token

所有需登录的接口需在请求头携带 Token：

```javascript
Authorization: Bearer <token>
```

### 权限控制

- **公开接口**：登录、注册、静态资源、健康检查
- **需登录接口**：大部分业务接口
- **管理员接口**：用户管理、统计接口

### 权限判断逻辑

- 普通用户只能查看和管理自己创建的摄像头
- 普通用户只能查看自己摄像头的检测记录 + 被分配的通知记录
- 管理员可查看和管理所有数据

## 与前端对接

| 前端配置        | 指向地址                                                |
| --------------- | ------------------------------------------------------- |
| `VITE_API_URL`  | `http://localhost:8080/api`（或开发环境用 `/api` 代理） |
| `VITE_FILE_URL` | `http://localhost:8080/api`                             |

### 开发环境代理

前端 `vite.config.ts` 默认配置：

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8080',
    changeOrigin: true,
  }
}
```

## 常见问题

- **数据库连接失败**：确认 MySQL 服务已启动，`.env` 中数据库配置正确
- **Token 验证失败**：检查请求头是否携带 `Authorization: Bearer <token>`
- **文件上传失败**：确认 `uploads` 目录有写入权限，文件大小不超过 20MB
- **跨域问题**：开发环境已配置 CORS，生产环境需配置 Nginx 反向代理

## 相关文档

- `README.md`（项目总览）
- `frontend/README.md`（前端应用）
- `algo-service/README.md`（算法服务）
- `miniprogram/README.md`（微信小程序）
