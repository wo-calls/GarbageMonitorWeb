# 前端应用（`frontend`）

## 概述

技术栈：Vue 3 + TypeScript + Vite + Pinia + Vue Router + Element Plus + Axios + ECharts。

实现功能：登录注册与权限路由、监控设备管理、检测记录管理、实时监控、地图监控、可视化大屏、管理员控制台与用户管理。

## 目录结构

```text
frontend/
  src/
    api/                # 接口封装
      request.ts        # 业务后端请求封装
      algo_request.ts   # 算法服务请求封装
      file_request.ts   # 文件服务请求封装
      user.ts           # 用户接口
      camera.ts         # 摄像头接口
      detection.ts      # 检测记录接口
      analysis.ts       # 分析统计接口
      classify.ts       # 垃圾分类接口
      notification.ts   # 通知接口
      algo_health.ts    # 算法服务健康检查
    components/         # 通用组件
      Layout.vue        # 页面布局组件
      AlgoHealthCheck.vue # 算法服务状态检查
      Charts/           # 图表组件
      MapSelector/      # 地图选择器
      MapViewer/        # 地图查看器
      Pagination/       # 分页组件
      VideoPlayer/      # 视频播放器
    views/              # 页面模块
      user/             # 用户相关（登录、注册、个人中心）
      camera/           # 监控设备管理
      detection/        # 检测记录管理
      monitor/          # 实时监控
      map/              # 地图监控
      Dashboard/        # 首页与可视化大屏
      admin/            # 管理员控制台
      settings/         # 系统设置
    router/             # 路由与鉴权守卫
    stores/             # Pinia 状态管理
    types/              # TypeScript 类型定义
    utils/              # 工具函数
    config/             # 应用配置
    assets/styles/      # 全局样式
  .env.example          # 环境变量模板
  vite.config.ts        # Vite 构建与代理配置
```

## 环境要求

- Node.js 18+

## 快速启动

### 1) 安装依赖

```bash
cd frontend
conda activate garbage-monitor
npm install
```

### 2) 配置环境变量

```bash
copy .env.example .env
```

根据本地环境修改 `.env` 中的服务地址，详见下方「环境变量」章节。

### 3) 启动开发服务器

```bash
npm run dev
```

默认访问：`http://localhost:3000`

## 构建与预览

```bash
npm run build
npm run preview
```

## 环境变量

| 变量                       | 默认值                         | 说明                              |
|--------------------------|-----------------------------|---------------------------------|
| `VITE_APP_TITLE`         | `垃圾分类智能监控系统`                | 页面标题                            |
| `VITE_MOCK`              | `false`                     | 是否启用前端 Mock 登录（无后端演示时设为 `true`） |
| `VITE_API_URL`           | `/api`                      | 业务后端 API 地址                     |
| `VITE_FILE_URL`          | `/api`                      | 文件服务 API 地址                     |
| `VITE_ALGO_URL`          | `http://localhost:5000/api` | 算法服务 API 地址                     |
| `VITE_ALGO_WS_URL`       | `ws://localhost:5000/ws`    | 算法服务 WebSocket 地址               |
| `VITE_PROXY_API_TARGET`  | `http://localhost:8080`     | 开发环境 API 代理目标                   |
| `VITE_PROXY_ALGO_TARGET` | `http://localhost:5000`     | 开发环境算法服务代理目标                    |
| `VITE_PROXY_FILE_TARGET` | `http://localhost:5001`     | 开发环境文件服务代理目标                    |

## 页面功能概览

### 公开页面

| 路由          | 页面       | 说明   |
|-------------|----------|------|
| `/login`    | Login    | 用户登录 |
| `/register` | Register | 用户注册 |

### 普通用户页面

| 路由                  | 页面               | 说明                 |
|---------------------|------------------|--------------------|
| `/dashboard`        | Dashboard        | 首页（数据概览）           |
| `/profile`          | Profile          | 个人中心               |
| `/camera`           | Camera           | 监控设备管理             |
| `/detection/record` | DetectionRecords | 检测记录管理             |
| `/monitor`          | Monitor          | 实时监控（WebSocket 推流） |
| `/map`              | Map              | 地图监控（摄像头位置标记）      |
| `/bigscreen`        | BigScreen        | 可视化大屏              |
| `/sms-notification` | SmsNotification  | 短信通知设置             |

### 管理员页面

| 路由             | 页面             | 说明           |
|----------------|----------------|--------------|
| `/admin`       | AdminDashboard | 管理员控制台（统计数据） |
| `/admin/users` | UserManagement | 用户管理         |

## 与后端对接

### API 请求封装

前端使用 Axios 封装请求，自动携带 Token：

```typescript
// 请求拦截器自动添加
config.headers.Authorization = `Bearer ${token}`;
```

### 开发环境代理

`vite.config.ts` 默认配置：

| 代理路径    | 目标地址                    | 说明       |
|---------|-------------------------|----------|
| `/api`  | `http://localhost:8080` | 业务后端 API |
| `/algo` | `http://localhost:5000` | 算法服务 API |
| `/file` | `http://localhost:5001` | 文件服务 API |

当 `.env` 中使用相对地址（如 `VITE_API_URL=/api`）时，可通过代理避免跨域。

### WebSocket 连接

实时监控页面通过 WebSocket 连接算法服务：

```typescript
const wsUrl = import.meta.env.VITE_ALGO_WS_URL; // ws://localhost:5000/ws
```

## 权限控制

### 路由守卫

- **公开路由**：登录、注册页面
- **需登录路由**：大部分业务页面
- **管理员路由**：`/admin/*` 路由需要管理员权限

### 权限判断逻辑

```typescript
// 路由守卫检查
if (requiresAuth && !userStore.isLoggedIn()) {
    next({name: "Login", query: {redirect: to.fullPath}});
}
if (requiresAdmin && !userStore.isAdmin()) {
    next({name: "Dashboard"});
}
```

## 常见问题

- **页面提示接口 404**：确认 `VITE_API_URL` 与开发代理配置一致
- **算法接口请求失败**：确认 `VITE_ALGO_URL`、`VITE_ALGO_WS_URL` 指向可访问服务
- **本地跨域问题**：开发环境优先使用相对路径（如 `/api`）并依赖 Vite 代理
- **登录后跳转登录页**：检查 Token 是否正确存储在 `localStorage.userInfo`
- **WebSocket 连接失败**：确认算法服务已启动，`VITE_ALGO_WS_URL` 配置正确

## 相关文档

- `README.md`（项目总览）
- `backend/README.md`（后端服务）
- `algo-service/README.md`（算法服务）
- `miniprogram/README.md`（微信小程序）
