# 后端服务（`backend`）

## 概述

技术栈：Flask + SQLAlchemy + MySQL + JWT。

实现功能：用户认证与管理、摄像头管理、检测记录管理、文件上传与访问、通知管理、管理端统计接口。

## 目录结构

```text
backend/
  api/                  # 路由层
    user.py             # 用户接口（登录、注册、个人中心）
    camera.py           # 摄像头接口（CRUD、状态管理）
    detection.py        # 检测记录接口（分页、处理、上传）
    file_api.py         # 文件上传接口
    admin.py            # 管理端统计接口
    notification.py     # 通知接口
  models/               # 数据模型
    user.py             # 用户模型
    camera.py           # 摄像头模型
    detection_record.py # 检测记录模型
    notification.py     # 通知模型
  utils/                # 工具模块
    jwt_utils.py        # JWT 认证装饰器
    response.py         # 统一响应格式
  uploads/              # 本地上传目录（运行时生成）
    avatar/             # 用户头像
    detection/          # 检测图片
  app.py                # 应用入口
  config.py             # 配置与环境变量
  extensions.py         # Flask 扩展初始化
  .env.example          # 环境变量模板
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

| 变量                         | 默认值                         | 说明                  |
|----------------------------|-----------------------------|---------------------|
| `MYSQL_HOST`               | `127.0.0.1`                 | MySQL 主机地址          |
| `MYSQL_PORT`               | `3306`                      | MySQL 端口            |
| `MYSQL_USER`               | `root`                      | MySQL 用户名           |
| `MYSQL_PASSWORD`           | 空                           | MySQL 密码            |
| `MYSQL_DATABASE`           | `garbage_classification_db` | 数据库名称               |
| `SECRET_KEY`               | -                           | Flask 密钥（生产环境必须修改）  |
| `JWT_SECRET_KEY`           | 同 `SECRET_KEY`              | JWT 签名密钥            |
| `JWT_ACCESS_TOKEN_EXPIRES` | `604800`                    | Token 有效期（秒，默认 7 天） |
| `UPLOAD_FOLDER`            | `./uploads`                 | 上传文件存储目录            |
| `SQLALCHEMY_ECHO`          | `0`                         | SQL 日志开关（1=开启）      |

## 接口概览

### 用户模块（/api/user）

| 接口          | 方法     | 说明     | 权限  |
|-------------|--------|--------|-----|
| `/login`    | POST   | 用户登录   | 公开  |
| `/register` | POST   | 用户注册   | 公开  |
| `/logout`   | POST   | 退出登录   | 公开  |
| `/profile`  | GET    | 获取个人信息 | 需登录 |
| `/profile`  | PUT    | 更新个人信息 | 需登录 |
| `/password` | PUT    | 修改密码   | 需登录 |
| `/list`     | GET    | 用户列表   | 管理员 |
| `/<id>`     | PUT    | 更新用户信息 | 管理员 |
| `/<id>`     | DELETE | 删除用户   | 管理员 |

### 摄像头模块（/api/camera）

| 接口             | 方法     | 说明      | 权限  |
|----------------|--------|---------|-----|
| `/page`        | GET    | 分页查询摄像头 | 需登录 |
| `/<id>`        | GET    | 获取摄像头详情 | 需登录 |
| ``             | POST   | 创建摄像头   | 需登录 |
| `/<id>`        | PUT    | 更新摄像头   | 需登录 |
| `/<id>`        | DELETE | 删除摄像头   | 需登录 |
| `/<id>/status` | PUT    | 更新摄像头状态 | 需登录 |
| `/map-markers` | GET    | 获取地图标记点 | 需登录 |

### 检测记录模块（/api/detection）

| 接口                | 方法     | 说明       | 权限  |
|-------------------|--------|----------|-----|
| `/record/page`    | GET    | 分页查询检测记录 | 需登录 |
| `/record/<id>`    | GET    | 获取检测记录详情 | 需登录 |
| `/record`         | POST   | 新增检测记录   | 需登录 |
| `/record/process` | PUT    | 处理检测记录   | 需登录 |
| `/record/<id>`    | DELETE | 删除检测记录   | 需登录 |
| `/record/clear`   | DELETE | 清空检测记录   | 管理员 |

### 文件模块（/api/file）

| 接口        | 方法   | 说明   | 权限  |
|-----------|------|------|-----|
| `/upload` | POST | 上传文件 | 需登录 |

### 管理端模块（/api/admin）

| 接口       | 方法  | 说明     | 权限  |
|----------|-----|--------|-----|
| `/stats` | GET | 获取统计数据 | 管理员 |

### 通知模块（/api/notification）

| 接口           | 方法  | 说明     | 权限  |
|--------------|-----|--------|-----|
| `/page`      | GET | 分页查询通知 | 需登录 |
| `/<id>/read` | PUT | 标记已读   | 需登录 |

### 静态资源（/api/static）

| 接口                     | 方法  | 说明      | 权限 |
|------------------------|-----|---------|----|
| `/<subdir>/<filename>` | GET | 获取上传的文件 | 公开 |

## 认证机制

### JWT Token

所有需登录的接口需在请求头携带 Token：

```javascript
Authorization: Bearer <token>
```

### 权限控制

- **公开接口**：登录、注册、静态资源
- **需登录接口**：大部分业务接口
- **管理员接口**：用户管理、统计接口、清空记录

### 权限判断逻辑

- 普通用户只能查看和管理自己创建的摄像头
- 普通用户只能查看自己摄像头的检测记录 + 被分配的通知记录
- 管理员可查看和管理所有数据

## 与前端对接

| 前端配置            | 指向地址                                          |
|-----------------|-----------------------------------------------|
| `VITE_API_URL`  | `http://localhost:8080/api`（或开发环境用 `/api` 代理） |
| `VITE_FILE_URL` | `http://localhost:8080/api`                   |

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
