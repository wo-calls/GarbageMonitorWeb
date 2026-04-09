# 微信小程序（`miniprogram`）

## 概述

技术栈：微信小程序原生框架 + Skyline 渲染引擎 + Glass-Easel 组件框架。

实现功能：登录注册与身份认证、清扫任务列表与详情、检测记录查看与处理、拍照上传清扫结果、个人中心与统计数据、实时任务轮询提醒。

## 目录结构

```text
miniprogram/
  components/          # 自定义组件
    navigation-bar/    # 顶部导航栏
    tab-bar/           # 底部标签栏
  images/              # 图标资源（SVG）
  pages/               # 页面模块
    index/             # 任务首页（任务列表、分组展示）
    login/             # 登录页
    register/          # 注册页
    task-detail/       # 任务详情页（检测记录、上传结果）
    profile/           # 个人中心页
  utils/               # 工具模块
    api.js             # 请求封装与 Token 管理
    config.js          # 配置集中定义
    detection-format.js# 检测结果解析工具
  app.js               # 小程序入口
  app.json             # 全局配置
  app.wxss             # 全局样式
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

| 配置项                                 | 说明                  |
|-------------------------------------|---------------------|
| `renderer: "skyline"`               | 使用 Skyline 渲染引擎     |
| `componentFramework: "glass-easel"` | 使用 Glass-Easel 组件框架 |
| `navigationStyle: "custom"`         | 自定义导航栏              |
| `lazyCodeLoading`                   | 按需注入组件代码            |

### API 配置（utils/config.js）

| 变量                | 默认值                     | 说明         |
|-------------------|-------------------------|------------|
| `baseUrl`         | `http://localhost:8080` | 后端服务地址     |
| `apiPrefix`       | `/api`                  | API 路径前缀   |
| `refreshInterval` | `30000`                 | 任务轮询间隔（毫秒） |

## 页面功能概览

| 页面   | 路由                               | 功能说明              |
|------|----------------------------------|-------------------|
| 登录   | `/pages/login/login`             | 用户名密码登录、跳转注册      |
| 注册   | `/pages/register/register`       | 用户注册、可选填邮箱手机      |
| 任务首页 | `/pages/index/index`             | 任务列表、按摄像头分组、待处理统计 |
| 任务详情 | `/pages/task-detail/task-detail` | 检测记录列表、拍照上传、批量处理  |
| 个人中心 | `/pages/profile/profile`         | 用户信息、统计数据、退出登录    |

## 与后端对接

小程序通过 `utils/api.js` 封装请求，自动携带 Token：

```javascript
// 请求头自动添加
Authorization: Bearer <token>
```

### 主要接口

| 接口                          | 方法   | 说明     |
|-----------------------------|------|--------|
| `/user/login`               | POST | 用户登录   |
| `/user/register`            | POST | 用户注册   |
| `/user/profile`             | GET  | 获取个人信息 |
| `/detection/record/page`    | GET  | 检测记录分页 |
| `/detection/record/process` | PUT  | 处理检测记录 |

## 相关文档

- `README.md`（项目总览）
- `backend/README.md`（后端服务）
- `frontend/README.md`（前端应用）
- `algo-service/README.md`（算法服务）
