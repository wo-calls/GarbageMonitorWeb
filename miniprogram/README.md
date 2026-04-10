# 微信小程序（`miniprogram`）

## 概述

技术栈：微信小程序原生框架 + Skyline 渲染引擎 + Glass-Easel 组件框架。

实现功能：登录注册与身份认证、清扫任务列表与详情、检测记录查看与处理、拍照上传清扫结果、个人中心与统计数据、实时任务轮询提醒。

## 目录结构

```text
miniprogram/
  components/          # 自定义组件
    navigation-bar/    # 顶部导航栏（自定义样式，支持返回/首页按钮）
    tab-bar/           # 底部标签栏（任务/我的切换）
  images/              # 图标资源（SVG）
  pages/               # 页面模块
    index/             # 任务首页（任务列表、按摄像头分组、待处理统计）
    login/             # 登录页（表单验证、密码显示切换）
    register/          # 注册页（表单验证、可选邮箱手机）
    task-detail/       # 任务详情页（检测记录、拍照上传、批量处理）
    profile/           # 个人中心页（用户信息、统计数据、下拉刷新）
  utils/               # 工具模块
    api.js             # 请求封装、Token 管理、超时处理
    auth.js            # 登录状态管理（Token/用户信息存取）
    config.js          # 环境配置（开发/生产环境切换）
    constants.js       # 常量定义（图片路径、分类颜色、分页大小）
    detection-format.js# 检测结果解析（分类统计、摘要生成）
    format.js          # 格式化工具（日期时间、相对时间、计数）
    validate.js        # 表单验证（用户名、密码、邮箱、手机号）
  app.js               # 小程序入口（全局状态、登录恢复）
  app.json             # 全局配置
  app.wxss             # 全局样式（CSS 变量设计系统）
  project.config.json  # 项目配置
```

## 环境要求

- 微信开发者工具 1.06+
- 微信基础库 3.0.0+

## 快速启动

### 1) 导入项目

1. 打开微信开发者工具
2. 选择「导入项目」
3. 目录选择 `miniprogram` 文件夹
4. AppID 使用 `wx39717b25c339ad1a`（或替换为自己的）

### 2) 开发环境设置

在微信开发者工具中：

1. 点击右上角「详情」
2. 选择「本地设置」
3. 勾选「不校验合法域名、web-view（业务域名）、TLS 版本以及 HTTPS 证书」

### 3) 启动调试

点击「编译」按钮即可预览小程序。

## 配置说明

### 全局配置（app.json）

| 配置项                              | 说明                      |
| ----------------------------------- | ------------------------- |
| `renderer: "skyline"`               | 使用 Skyline 渲染引擎     |
| `componentFramework: "glass-easel"` | 使用 Glass-Easel 组件框架 |
| `navigationStyle: "custom"`         | 自定义导航栏              |
| `lazyCodeLoading`                   | 按需注入组件代码          |

### API 配置（utils/config.js）

| 变量              | 默认值                  | 说明                 |
| ----------------- | ----------------------- | -------------------- |
| `baseUrl`         | `http://localhost:8080` | 后端服务地址         |
| `apiPrefix`       | `/api`                  | API 路径前缀         |
| `refreshInterval` | `30000`                 | 任务轮询间隔（毫秒） |
| `requestTimeout`  | `15000`                 | 请求超时时间（毫秒） |

### 环境切换

在 `utils/config.js` 中修改 `currentEnv`：

```javascript
const currentEnv = "dev"; // 开发环境
// const currentEnv = 'prod'  // 生产环境
```

## 设计系统

全局样式使用 CSS 变量实现设计令牌（Design Tokens），定义在 `app.wxss`：

### 颜色变量

| 变量                     | 值        | 用途      |
| ------------------------ | --------- | --------- |
| `--color-primary`        | `#07c160` | 主色调    |
| `--color-danger`         | `#fa5151` | 危险/警告 |
| `--color-text`           | `#1a1a1a` | 主文本    |
| `--color-text-secondary` | `#666666` | 次要文本  |
| `--color-bg`             | `#f5f6f8` | 页面背景  |
| `--color-bg-card`        | `#ffffff` | 卡片背景  |

### 间距变量

| 变量           | 值      |
| -------------- | ------- |
| `--spacing-xs` | `8rpx`  |
| `--spacing-sm` | `16rpx` |
| `--spacing-md` | `24rpx` |
| `--spacing-lg` | `32rpx` |

### 圆角变量

| 变量          | 值      |
| ------------- | ------- |
| `--radius-sm` | `12rpx` |
| `--radius-md` | `16rpx` |
| `--radius-lg` | `20rpx` |
| `--radius-xl` | `24rpx` |

## 页面功能概览

| 页面     | 路由                             | 功能说明                                     |
| -------- | -------------------------------- | -------------------------------------------- |
| 登录     | `/pages/login/login`             | 用户名密码登录、密码显示切换、跳转注册       |
| 注册     | `/pages/register/register`       | 用户注册、表单验证、可选填邮箱手机           |
| 任务首页 | `/pages/index/index`             | 任务列表、按摄像头分组、待处理统计、下拉刷新 |
| 任务详情 | `/pages/task-detail/task-detail` | 检测记录列表、拍照上传、批量处理、任务选择   |
| 个人中心 | `/pages/profile/profile`         | 用户信息、统计数据、下拉刷新、退出登录       |

## 与后端对接

小程序通过 `utils/api.js` 封装请求，自动携带 Token：

```javascript
// 请求头自动添加
Authorization: Bearer <token>
```

### 主要接口

| 接口                        | 方法 | 说明         |
| --------------------------- | ---- | ------------ |
| `/user/login`               | POST | 用户登录     |
| `/user/register`            | POST | 用户注册     |
| `/user/profile`             | GET  | 获取个人信息 |
| `/detection/record/page`    | GET  | 检测记录分页 |
| `/detection/record/process` | PUT  | 处理检测记录 |

### 请求参数

检测记录分页接口支持以下参数：

| 参数           | 类型    | 说明                         |
| -------------- | ------- | ---------------------------- |
| `current`      | number  | 当前页码                     |
| `size`         | number  | 每页数量                     |
| `cameraId`     | number  | 摄像头 ID（可选）            |
| `processed`    | number  | 处理状态：0 待处理，1 已处理 |
| `notifiedOnly` | boolean | 仅返回已通知记录             |

## 相关文档

- `README.md`（项目总览）
- `backend/README.md`（后端服务）
- `frontend/README.md`（前端应用）
- `algo-service/README.md`（算法服务）
