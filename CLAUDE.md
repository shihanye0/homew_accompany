# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Computer Vision-based Homework Companion System** (作业陪伴系统) - an intelligent learning assistance system that monitors students during homework sessions using real-time computer vision. The system consists of three main components:

1. **Student Desktop Client** (PyQt6) - Monitors student posture, focus, and objects via webcam
2. **Backend Server** (FastAPI) - Handles authentication, data storage, and real-time communication
3. **Parent Web Frontend** (React + TypeScript) - Allows parents to monitor children remotely

## Architecture

### Three-Tier System
- **Desktop Client** → **Backend API** → **Web Frontend**
- Communication: HTTP polling (every 5 seconds) for real-time updates
- Authentication: JWT tokens
- Data flow: Client captures → Server stores → Web displays

### Key Technologies
- **Client**: PyQt6, MediaPipe (pose detection), YOLO (object detection), OpenCV
- **Server**: FastAPI, SQLAlchemy, MySQL/PostgreSQL, Redis (caching), JWT
- **Web**: React 19, TypeScript, Ant Design, Zustand (state), ECharts (charts), Vite

## Common Commands

### Backend Server (FastAPI)
```bash
# Start server
cd server
python run_server.py

# Run tests
cd server
pytest

# Database migrations
cd server
python auto_migrate.py

# Create MySQL database
cd server
python create_mysql_database.py
```

### Desktop Client (PyQt6)
```bash
# Start client
cd client
python run_client.py

# Run tests
cd client
pytest

# Test dependencies
cd client
python test_dependencies.py
```

### Web Frontend (React)
```bash
# Install dependencies
cd web-parent
npm install

# Start dev server (http://localhost:3000)
cd web-parent
npm run dev

# Build for production
cd web-parent
npm run build

# Run tests
cd web-parent
npm test

# Run tests in watch mode
cd web-parent
npm run test:watch
```

### Full System Testing
```bash
# Run comprehensive tests (from root)
python comprehensive_test_week1_7.py

# Test all fixes
python test_all_fixes.py

# Quick load test
python quick_load_test.py
```

## Project Structure

### Backend (`server/`)
```
server/app/
├── api/v1/              # API endpoints
│   ├── auth.py         # Authentication (login, register)
│   ├── sessions.py     # Learning session management
│   ├── parent.py       # Parent-child binding, monitoring
│   ├── messages.py     # Message system
│   ├── statistics.py   # Data analysis and reports
│   └── settings.py     # User settings
├── models/             # SQLAlchemy database models
├── schemas/            # Pydantic request/response schemas
├── services/           # Business logic layer
├── core/               # Core utilities (security, cache)
├── middleware/         # Request/response middleware
└── main.py            # FastAPI application entry
```

### Desktop Client (`client/src/`)
```
client/src/
├── ui/                 # PyQt6 UI components
│   ├── main_window.py # Main monitoring window
│   ├── login_window.py # Login/register window
│   └── components/    # Reusable UI widgets
├── core/              # Core detection modules
│   ├── posture_detector.py    # MediaPipe pose detection
│   ├── focus_analyzer.py      # Focus calculation
│   └── object_detector.py     # YOLO object detection
├── api/               # HTTP client for backend
├── data/              # Local SQLite database
└── utils/             # Helper utilities
```

### Web Frontend (`web-parent/src/`)
```
web-parent/src/
├── pages/             # Page components
│   ├── Login/        # Login page
│   ├── Dashboard/    # Main dashboard
│   ├── Monitor/      # Real-time monitoring
│   ├── Analysis/     # Data analysis
│   └── Calendar/     # Learning calendar
├── api/              # API client layer
├── store/            # Zustand state management
├── components/       # Reusable components
├── utils/            # Utilities (request, format)
└── types/            # TypeScript type definitions
```

## Key Architectural Patterns

### Real-Time Communication
- **WebSocket-first** architecture: All real-time data flows through WebSocket
- Child endpoint: `ws://host/api/v1/ws/status/{user_id}?token=...`
- Parent endpoint: `ws://host/api/v1/ws/parent/{parent_id}?token=...`
- ConnectionManager uses split registries: `child_connections` / `parent_connections`
- HTTP polling retained as degraded fallback only (60s intervals)
- SSE system deprecated (replaced by WebSocket push)

### Data Synchronization
- Client → Server: Real-time status via WebSocket every 5 seconds during active learning
- Server → Web: Parents receive push updates via WebSocket (child_status_update, child_session_ended)
- Messages: Server pushes via WebSocket to child (parent_message type), 60s HTTP poll as fallback
- Local caching: Client uses SQLite for offline capability, batch sync every 5 minutes

### Parent-Child Binding
- Parents create accounts via web frontend
- Children create accounts via desktop client
- Binding: Parent enters child's username to establish relationship
- One parent can monitor multiple children

### Session Management
- Sessions track learning periods with start/end times
- Real-time metrics: posture, focus score, detected objects
- Historical data: Stored for reports and analysis

### Authentication Flow
1. User registers/logs in → Server issues JWT token
2. Token stored locally (client: token.json, web: localStorage)
3. All API requests include `Authorization: Bearer <token>` header
4. Token auto-refresh on expiry

## Database Schema

### Core Tables
- `users` - User accounts (students and parents)
- `sessions` - Learning session records
- `parent_child_bindings` - Parent-child relationships
- `messages` - System messages and notifications
- `settings` - User preferences
- `achievements` - Gamification achievements (planned)

### Key Relationships
- User (parent) → ParentChildBinding ← User (child)
- User (child) → Sessions (one-to-many)
- User → Messages (one-to-many)

## Development Workflow

### Adding New Features
1. **Backend**: Add model → schema → service → API endpoint
2. **Client**: Add UI component → integrate with API client
3. **Web**: Add page/component → connect to API → update store

### Testing Strategy
- Backend: pytest for API endpoints and services
- Client: pytest-qt for UI components, hypothesis for property tests
- Web: Vitest + React Testing Library
- Integration: End-to-end test scripts in root directory

### Performance Considerations
- Redis caching for frequently accessed data (user info, session stats)
- Database indexes on foreign keys and frequently queried fields
- Async operations for I/O-bound tasks (file uploads, external APIs)
- Client-side debouncing for real-time updates

## Common Issues & Solutions

### Camera/MediaPipe Issues
- MediaPipe requires specific versions: `mediapipe==0.10.14`
- Camera handle errors: Check `diagnose_camera_handle_error.py`
- Test MediaPipe: `python simple_mediapipe_test.py`

### Database Connection Issues
- MySQL: Run `python create_mysql_database.py` to initialize
- Check connection: `python test_mysql_connection.py`
- Migration issues: Use `python auto_migrate.py`

### Web Frontend API Connection
- Ensure backend is running on `http://localhost:8000`
- Check `.env` file: `VITE_API_BASE_URL=http://localhost:8000`
- CORS: Backend allows `http://localhost:3000` by default

### Message System
- Primary: WebSocket push (parent_message type to child, message_status to parent)
- Fallback: HTTP polling every 60 seconds (GET /api/v1/messages/unread)
- Mark as read: POST /api/v1/messages/{message_id}/read

## Environment Configuration

### Backend `.env` (server/)
```env
DATABASE_URL=mysql+pymysql://user:password@localhost/homework_accompany
SECRET_KEY=your-secret-key-here
REDIS_URL=redis://localhost:6379/0
DEBUG=True
```

### Web Frontend `.env` (web-parent/)
```env
VITE_API_BASE_URL=http://localhost:8000
```

## Important Notes

### Time Handling
- All times stored in UTC in database
- Display times converted to Beijing Time (UTC+8) in 24-hour format
- Use `python-dateutil` for timezone conversions

### Thread Safety (Client)
- PyQt6 UI updates MUST happen on main thread
- Use `QMetaObject.invokeMethod` or signals for cross-thread UI updates
- Camera operations run in separate thread

### API Response Format
```python
{
    "success": bool,
    "data": any,
    "error": str | None,
    "meta": {
        "total": int,
        "page": int,
        "limit": int
    }
}
```

### Focus Score Calculation
- Based on posture quality (0-100)
- Factors: head position, body alignment, sitting duration
- Sliding window average over 30 seconds

## Deployment

### Client Packaging
```bash
cd client
pyinstaller --onefile --windowed run_client.py
```

### Backend Deployment
- Use Gunicorn + Uvicorn workers
- Configure MySQL/PostgreSQL for production
- Set up Redis for caching
- Enable HTTPS with reverse proxy (Nginx)

### Web Frontend Deployment
```bash
cd web-parent
npm run build
# Deploy dist/ folder to static hosting or CDN
```

## Documentation References

- System Design: `系统设计文档.md`
- Database Schema: `数据库表结构说明.md`
- Data Sync Mechanism: `数据同步机制说明.md`
- Installation Guide: `README-安装说明.md`
- Week 7 Guide: `Week7-使用指南.md`
- MCP & Skills Guide: `MCP-Skills使用指南.md`

## MCP 自动切换机制

> 当一个 MCP 不可用时，自动切换到同类型的备用 MCP，确保系统可运行性。

### 网页搜索类 MCP（优先级从高到低）
1. **web-search-prime** - ZAi 智能搜索（已配置 API Key）
2. **tavily** - Tavily 高级搜索（已配置 API Key）
3. **exa** - Exa 语义搜索（已配置 API Key）
4. **open-websearch** - 多引擎免费搜索
5. **linkup** - Linkup 实时搜索（已配置 API Key）

### 网页抓取类 MCP（优先级从高到低）
1. **firecrawl** - Firecrawl 智能抓取（已配置 API Key）
2. **fetcher** - 通用网页获取
3. **chrome-devtools** - Chrome 开发者工具

### 自动切换规则
- MCP 调用失败时，立即跳过，尝试下一个同类型 MCP
- 不需要询问 Boss，直接切换
- 记录失败原因，但不停止任务
- 所有备选失败后，尝试基础工具（curl/wget）

## Skills 快速参考

| Skill | 触发词 | 用途 |
|-------|--------|------|
| `/thesis-rewrite` | 论文重写/润色 | 学术论文改写、降重 |
| `/humanizer-cn` | 中文去AI化 | 中文文本去除AI痕迹 |
| `/de-ai-fy` | 通用去AI化 | 任何内容去除AI痕迹 |
| `/websocket-migrate` | HTTP转WebSocket | HTTP polling 迁移到 WebSocket |
| `/data-crawl` | YOLO数据集 | YOLO 目标检测数据集爬取 |
| `/frontend-debug` | 前端调试 | React Dashboard 无数据等问题 |
| `/context-compact` | 上下文压缩 | 压缩对话上下文 |
| `/competitive-intelligence` | competitive intel | 交互式竞争情报卡片 |
| `/competitive-analysis` | competitive analysis | 竞争分析与战略建议 |

## 全局规则参考

本项目的所有通用规则遵循全局配置：
- **全局规则**: `~/.claude/CLAUDE.md` — 包含 34 条核心规则
- **Harness 约束**: `~/.claude/rules/harness.md` — 硬边界、软边界、停止条件
- **Team/Context**: `~/.claude/rules/team-context.md` — Agent 隔离、KV Cache 优化
- **Agent 编排**: `~/.claude/rules/agents.md` — Scope 边界、协作约束
- **代码风格**: `~/.claude/rules/coding-style.md` — immutability、错误处理
- **安全规则**: `~/.claude/rules/security.md` — 安全检查清单
- **测试规则**: `~/.claude/rules/testing.md` — 覆盖率要求、TDD 流程

> 注意：以上规则文件在全局 `~/.claude/` 目录下，所有项目共享。本文件（项目 CLAUDE.md）只保留项目专属内容。

## 项目专属补充规则

### 1. 规范编程核心原则

**规范编程**是指在软件开发过程中遵循标准化、可重复、可追溯的工作流程。本项目要求：

**文件位置精确匹配**：
- 当 Boss 说"当前目录下的X文件"、"这里的文件"时，**只搜索当前工作目录**
- 不搜索父目录、兄弟文件夹或常见项目位置
- 如需搜索其他位置，明确说明并等待确认

**环境验证先行**：
- 运行训练脚本、爬虫脚本前，必须验证 Python 环境
- 检查步骤：1) `which python` 确认解释器 2) `python -c "import xxx"` 验证依赖 3) 检查 API keys 是否设置
- 报告验证结果后再执行脚本

**大型任务分 session**：
- 涉及 >5 个文件或 >40 次工具调用的任务，必须分 session 执行
- 每个 session 只做一个模块或子任务
- 任务开始前先用 `.compact` 清一次上下文

**迁移任务单文件操作**：
- HTTP → WebSocket 等迁移任务，一次只改一个文件
- 改完验证通过后，compact 上下文，再改下一个
- 不要试图一次理解整个代码库再开始改

### 2. 代码质量核心原则（来自 AI_CODING_SKILLS）

**精准改动**：
- 编辑现有代码时，不"改进"相邻代码、注释或格式
- 不重构没坏的东西，匹配现有风格
- 如果发现无关死代码，说出来——不要删除
- 每行改动应能追溯到用户的请求
- 只清理自己改动造成的孤岛

**简单优先**：
- 不做超出需求的功能
- 单次使用的代码不抽象
- 不加没被要求的"灵活性"
- 如果写了 200 行能 50 行解决，重写

### 6. 调试协议

**遇到 Bug 时**：
1. 先确认问题症状和复现条件
2. 再定位根因（数据库/前端/后端）
3. 最后修复
4. **不要过早下结论**（如"数据库为空"），先验证假设

**调试前必做**：
- 验证环境/解释器路径是否正确（`which python`）
- 确认 Boss 报告的具体错误信息
- 检查字段名是否匹配（前端 vs 后端）
- 确认数据库连接和数据是否存在

**常见错误排查路径**：
| 症状 | 可能原因 | 排查方向 |
|------|---------|---------|
| 前端无数据 | 字段名不匹配/API 错误/数据库空 | 检查 response 字段 vs 前端使用字段 |
| 构建失败 | 依赖缺失/版本冲突/路径问题 | 检查 import、package.json |
| 服务不可用 | 端口被占用/进程未启动 | 检查端口、启动日志 |

**调试后必须验证**：
- 确认修复生效，不是 workaround
- 展示实际验证结果

完成完整功能模块开发后，必须进行代码审计检查：
- 使用 `/simplify` 技能扫描代码质量和规范性
- 检查改动范围内是否有冗余代码、无用注释、未使用导入
- 验证改动是否在需求范围内
- 审计报告提交给 Boss 确认

审计触发条件（满足任一）：
- 单次会话修改超过 3 个文件
- 涉及架构变更或核心模块重构
- 涉及 API 接口变更
- Boss 明确要求检查代码质量

### 3. 任务完成文档规则

完成以下类型的任务时，必须写一份 markdown 文档：
- 完整的项目模块（如：WebSocket通信系统、数据采集pipeline、YOLO训练系统）
- 明确的技术方向（如：前端实时推送方案、数据库优化方案）
- 解决重大问题（如：性能瓶颈修复、安全漏洞修复）

**命名格式**：`今天日期-任务名称.md`（如 `2026-04-18-WebSocket通信系统.md`）

**保存位置**：项目根目录

**文档模板**：
```markdown
# 任务名称

## 任务目标
[一句话描述要解决的问题或实现的功能]

## 实现方案
[技术选型、关键设计决策、为什么这样做]

## 关键文件
- [文件路径]: [作用说明]

## 工作流程
1. [步骤1]
2. [步骤2]

## 遇到的问题与解决
- 问题1: [描述] → [解决方案]

## 验证方式
[如何验证功能正常工作]

## 注意事项
- [需要关注的点]
```

### 4. 多 Agent 协作规则（项目专属）

本项目采用**多 Agent 并行开发**模式作为默认开发方式。

**自动触发条件 → Agent/Skill 映射**：

| 触发条件 | 自动调用 | 说明 |
|---------|---------|------|
| 完成代码修复/功能开发 | `/code-audit` | 代码审计与质量检查 |
| 单次会话修改超过 3 个文件 | `/code-audit` | 触发代码审查 |
| 涉及架构变更或核心模块重构 | `/code-audit` | 深度代码审查 |
| 涉及 API 接口变更 | `/code-audit` | API 规范检查 |
| 遇到 bug/错误 | `/systematic-debugging` | 系统化调试 |
| 前端显示无数据/Monitor 状态错误 | `/frontend-debug` | 前端调试 |
| Dashboard 无数据/图表不显示 | `/frontend-debug` | 可视化调试 |
| 工具调用超过 35 次 | `/context-compact` | 上下文压缩 |
| 大型重构/代码迁移 | `/context-compact` | 分 session |
| 论文/毕业论文重写 | `/thesis-rewrite` | 论文重写润色 |
| 中文文本去 AI 痕迹 | `/humanizer-cn` | 中文去 AI 化 |
| 通用文本去 AI 痕迹 | `/de-ai-fy` | 通用去 AI 化 |
| 参考文献数量限制（≤15等） | `/reference-count` | 参考文献控制 |
| HTTP polling 转 WebSocket | `/websocket-migrate` | WebSocket 迁移 |
| YOLO 数据集爬取/下载 | `/data-crawl` | 数据集爬取 |
| 需要数据可视化 | `/chart-visualization` | 图表生成 |
| 需要 PPT 演示 | `/ppt-generation` | PPT 生成 |
| 涉及安全功能/用户输入 | `/security-review` | 安全审查 |
| 遇到构建失败 | Agent: `build-error-resolver` | 构建错误解决 |
| 涉及数据库设计/优化 | Agent: `database-reviewer` | 数据库审查 |
| 涉及 Python 代码 | Agent: `python-reviewer` | Python 审查 |
| 涉及 TypeScript/React | Agent: `typescript-reviewer` | TS 审查 |
| 涉及性能优化 | Agent: `performance-optimizer` | 性能优化 |

**Agent 团队配置（本项目）**：

| Agent | 职责范围 |
|-------|---------|
| backend-developer | server/ 目录 - FastAPI/数据库/API |
| frontend-developer | client/src/ + web-parent/src/ - React/PyQt6 UI |
| code-reviewer | 全局代码审查 |
| test-engineer | 全局测试覆盖 |

**多 Agent 开发流程**：

```
Boss 提出任务
     ↓
分析需求，确定涉及模块
     ↓
并行启动 Agent：
├─ backend-developer → 开发后端 API/数据库
└─ frontend-developer → 开发前端 UI
     ↓
code-reviewer → 代码审查
     ↓
test-engineer → 测试验证
     ↓
整合结果，向 Boss 汇报
```

**何时使用单 Agent**（需要明确说明）：
- "只需要改后端"
- "只改一个文件"
- "这是一个小修复"
- "不需要前端"

**Skill 调用**：
- 多 Agent 协作：`/multi-agent-team`
- 并行任务分发：`/dispatching-parallel-agents`
- Agent 管理：`/agent-management`

**注意事项**：
- 并行 Agent 使用独立 session，不共享 context
- 通过结构化摘要传递信息，不粘贴大段代码
- 每个 Agent 有明确的 scope 边界，不可越界
- 本项目的 Agent Scope：
  - backend-developer: server/
  - frontend-developer: client/src/ + web-parent/src/

### 5. 论文/学术写作规则（重要）

本项目涉及毕业论文、课程论文等学术写作任务。必须严格遵守以下规则：

**写作 Skills 使用规范**：
| Skill | 触发词 | 适用场景 |
|-------|--------|---------|
| `/humanizer-cn` | 去AI化 | 中文文本去除AI痕迹，让文字更自然 |
| `/thesis-rewrite` | 论文重写 | 学术论文整体改写、降重 |
| `/de-ai-fy` | 通用去AI化 | 任何文本去除AI生成痕迹 |
| `/reference-count` | 参考文献 | 参考文献数量控制（≤15等限制） |

**格式规范**：
- **括号格式**：中文括号 `（内容）` 统一转换为 `（内容）`，不要使用英文半角括号
- **图引用说明**：必须补充图号引用，格式如"如图X所示"、"（图X）"
- **参考文献数量**：严格按照 Boss 要求（如 ≤15 篇），不可超出
- **避免枚举格式**：禁止使用 `(1)(2)(3)` 或 `①②③` 等枚举，改用自然段落叙述

**风格要求**：
- 保持学术性的同时降低 AIGC 率
- 句式结构有变化，避免平淡
- 避免 AI 常见过渡句（如"首先、其次、最后"）
- 使用自然、人类化的表达方式
- 可以适当加入自然的句子结构和口语化表达

**质量检查（交付前必做）**：
1. 检查是否有枚举项 `(1)(2)(3)`，有则改为自然叙述
2. 参考文献数量是否符合要求
3. 风格是否自然（非明显 AI 生成）
4. 括号格式是否统一（中文括号）
5. 图表引用是否完整

**上下文管理**：
- 论文写作会话建议单独进行，不与代码开发混合
- 上下文超过 70% 时主动使用 `/context-compact`
- 大型论文分 session 处理，每个 session 只做一到两章