# 作业陪伴系统 - 家长端 Web 前端

## 项目简介

家长端 Web 前端是作业陪伴系统的远程监控平台，让家长可以通过浏览器实时查看孩子的学习状态、历史数据和学习报告。

## 技术栈

- **框架**: React 18 + TypeScript
- **UI 组件库**: Ant Design 5
- **状态管理**: Zustand
- **路由**: React Router 6
- **图表库**: Apache ECharts
- **HTTP 客户端**: Axios
- **WebSocket**: Socket.io-client
- **构建工具**: Vite
- **样式**: Tailwind CSS + Ant Design

## 项目结构

```
web-parent/
├── src/
│   ├── api/                 # API 调用层
│   │   ├── auth.ts         # 认证 API
│   │   ├── children.ts     # 孩子管理 API
│   │   └── statistics.ts   # 统计数据 API
│   ├── components/          # 通用组件
│   ├── pages/              # 页面组件
│   │   ├── Login/          # 登录页面
│   │   └── Dashboard/      # 主仪表板
│   ├── store/              # Zustand 状态管理
│   │   ├── authStore.ts    # 认证状态
│   │   └── childrenStore.ts # 孩子列表状态
│   ├── utils/              # 工具函数
│   │   ├── request.ts      # Axios 封装
│   │   ├── format.ts       # 格式化工具
│   │   └── constants.ts    # 常量定义
│   ├── types/              # TypeScript 类型
│   │   ├── api.ts          # API 类型
│   │   └── models.ts       # 数据模型类型
│   ├── App.tsx             # 应用入口
│   ├── main.tsx            # 主入口
│   └── router.tsx          # 路由配置
├── .env                    # 环境变量
├── package.json
├── vite.config.ts
└── tailwind.config.js
```

## 快速开始

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

### 预览生产版本

```bash
npm run preview
```

## 环境变量

在 `.env` 文件中配置：

```
VITE_API_BASE_URL=http://localhost:8000
```

## 功能特性

### 已完成 (Day 1)

- ✅ 项目搭建和配置
- ✅ 登录页面 UI
- ✅ 路由配置
- ✅ 认证状态管理
- ✅ API 调用封装
- ✅ 主仪表板框架

### 开发中

- ⏳ 实时监控页面
- ⏳ 历史数据分析
- ⏳ 学习报告生成
- ⏳ WebSocket 实时更新

## 设计风格

- **配色方案**: Trust Blue (#2563EB) + 温馨色调
- **设计风格**: Minimalism + Soft UI Evolution
- **字体**: 系统默认字体栈
- **图标**: Ant Design Icons

## 开发规范

- 使用 TypeScript 进行类型检查
- 遵循 ESLint 代码规范
- 组件使用函数式组件 + Hooks
- 状态管理使用 Zustand
- API 调用统一使用 axios 封装

## 与后端对接

后端 API 地址: http://localhost:8000

主要接口：
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/parent/children` - 获取孩子列表
- `GET /api/v1/statistics/range` - 获取统计数据

## 开发计划

- **Day 1**: ✅ 项目搭建和登录页面
- **Day 2**: 主仪表板和多孩子管理
- **Day 3**: 实时监控和深度分析
- **Day 4**: 学习日历和消息功能
- **Day 5**: 优化和测试

## 注意事项

1. 确保后端服务已启动 (http://localhost:8000)
2. 首次登录需要使用已注册的账号
3. 开发环境使用代理转发 API 请求
4. 生产环境需要配置正确的 API 地址

## 许可证

MIT
