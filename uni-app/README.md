# 垃圾清扫助手（uni-app）

基于 uni-app + Vue3 开发的垃圾监测清扫任务管理小程序/H5应用。

## 项目结构

```text
uni-app/
├── components/              # 公共组件
│   ├── custom-navbar/       # 自定义导航栏
│   └── tab-bar/             # 底部标签栏
├── pages/                   # 页面
│   ├── index/               # 任务列表首页
│   ├── login/               # 登录页
│   ├── register/            # 注册页
│   ├── task-detail/         # 任务详情页
│   └── profile/             # 个人中心
├── static/                  # 静态资源
│   └── images/              # 图标、图片
├── utils/                   # 工具函数
│   ├── api.js               # HTTP请求封装
│   ├── auth.js              # 登录状态管理
│   ├── config.js            # 环境配置
│   ├── constants.js         # 常量定义
│   ├── detection-format.js  # 检测数据格式化
│   ├── format.js            # 通用格式化
│   └── validate.js          # 表单验证
├── App.vue                  # 应用根组件（全局样式、全局数据）
├── main.js                  # 应用入口（Vue3 createApp）
├── manifest.json            # 应用配置（名称、版本、平台）
├── pages.json               # 页面路由与导航配置
├── uni.scss                 # uni-app 内置 SCSS 变量
├── index.html               # H5 入口模板
```

## 技术栈

- **框架**: uni-app（Vue3）
- **样式**: CSS 变量 + rpx 响应式单位
- **路由**: uni-app 原生路由
- **网络**: uni.request 封装
- **存储**: uni.setStorageSync / uni.getStorageSync

## 开发环境

- HBuilderX 5.0+
- Node.js 18+

## 运行方式

### HBuilderX 内置运行（推荐）

1. 打开 HBuilderX
2. 文件 → 打开目录 → 选择 `uni-app` 文件夹
3. 点击工具栏「运行」→ 选择运行到浏览器/微信开发者工具/模拟器

### 页面说明

| 页面     | 路径                            | 说明                                 |
| -------- | ------------------------------- | ------------------------------------ |
| 首页     | `pages/index/index`             | 任务列表，支持筛选全部/待处理/已完成 |
| 任务详情 | `pages/task-detail/task-detail` | 摄像头检测记录、上传清扫结果         |
| 个人中心 | `pages/profile/profile`         | 用户信息、统计数据、账号信息         |
| 登录     | `pages/login/login`             | 账号密码登录                         |
| 注册     | `pages/register/register`       | 新用户注册                           |

## 核心功能

- **任务管理**: 查看各摄像头的垃圾检测任务，按状态筛选
- **检测记录**: 查看历史检测图片、时间、垃圾类别统计
- **清扫上报**: 拍照上传清扫结果，填写清扫说明
- **批量处理**: 支持批量完成同一摄像头的多条任务
- **个人中心**: 查看任务统计（全部/待处理/已完成）

## 配置说明

### 接口地址

修改 `utils/config.js`：

```javascript
const ENV = {
  dev: {
    baseUrl: "http://localhost:8080", // 开发环境
    apiPrefix: "/api",
  },
  prod: {
    baseUrl: "https://your-domain.com", // 生产环境
    apiPrefix: "/api",
  },
};
```

### 主题颜色

在 `App.vue` 的 `<style>` 中修改 CSS 变量：

```css
page {
  --color-primary: #07c160; /* 主色调 */
  --color-danger: #fa5151; /* 危险/警告 */
  --color-bg: #f5f6f8; /* 页面背景 */
  --color-bg-card: #ffffff; /* 卡片背景 */
}
```

## 注意事项

1. **自定义导航栏**: 所有页面使用 `custom-navbar` 组件，`pages.json` 中设置 `navigationStyle: "custom"`
2. **底部安全区**: `tab-bar` 组件已适配 iPhone 底部安全区
3. **图片上传**: 任务详情页使用 `uni.chooseImage` 选择图片，支持预览和删除
4. **下拉刷新**: 首页和个人中心支持下拉刷新，任务详情页支持下拉刷新检测记录
