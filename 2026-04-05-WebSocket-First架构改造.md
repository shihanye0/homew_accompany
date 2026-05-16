# WebSocket-First 架构改造完成

日期: 2026-04-05

## 改造目标

将系统从混乱的 HTTP轮询+WebSocket+SSE 三套并存，统一为 **WebSocket-first** 实时通信架构。

## 改造前的问题

| 问题 | 详情 |
|------|------|
| 数据冗余传输 | Client 同时通过 WS status_update(5s) 和 HTTP heartbeat(30s) 发送相同的 posture/focus 数据 |
| 架构不一致 | Dashboard 禁用 WS 用 HTTP 轮询(10s)，Monitor 用 WS+HTTP 混合模式 |
| 三套实时系统并存 | WebSocket ConnectionManager + SSE Manager + HTTP Polling 同时运行 |
| 连接管理缺陷 | child/parent 共用同一个连接字典，可能互相覆盖 |
| 页面切换断连 | WS 连接由各页面独立管理，切换页面时断开重连 |

## 改造内容

### Phase 1: Server 端

**文件: `server/app/api/v1/websocket.py`**
- `ConnectionManager` 拆分为双注册表: `child_connections` + `parent_connections`
- 新增 `send_to_child()` / `send_to_parent()` / `is_child_online()` / `is_parent_online()` 方法
- `handle_status_update()` 增强: 合并 HTTP heartbeat 的完整数据持久化 (posture_stats, focus_trend, last_activity_time 等)
- 新增 `cleanup_stale_connections()` 健康检查方法

**文件: `server/app/api/v1/parent.py`**
- `send_message_to_child()`: DB 保存后通过 WS 推送 `parent_message` 给孩子
- `is_online` 检查改用 `is_child_online()`

**文件: `server/app/api/v1/messages.py`**
- SSE 推送替换为 WS: `connection_manager.send_message()` 替代 `sse_manager.broadcast_to_user()`
- 移除 `GET /messages/stream` SSE 端点
- 移除 SSE 相关导入

**文件: `server/app/main.py`**
- 移除 SSE cleanup task 启动/关闭
- 新增 WS 连接健康检查后台任务 (60s 周期)

**文件: `server/app/core/sse_manager.py`**
- 标记为废弃

### Phase 2: Client 端 (PyQt6)

**文件: `client/src/ui/main_window.py`**
- 移除 `session_heartbeat_timer` (30s HTTP 心跳) 及相关方法/字段
- 移除 `_update_session_heartbeat()` 方法 (~110行代码)
- 移除 `_update_heartbeat_indicator()` 方法
- 移除 `heartbeat_status_signal` 信号
- `_on_report_timer()` 增强: 包含完整心跳数据 (realtime_focus, average_focus, posture_stats, focus_trend)
- `message_poll_timer` 从 5s 降为 60s (WS 推送为主，轮询仅兜底)
- 状态栏指示器从 "心跳" 改为 "WS" 状态

**定时器变化: 6 → 5**

| 定时器 | 改造前 | 改造后 |
|--------|--------|--------|
| report_timer (WS) | 5s (基础数据) | 5s (完整心跳数据) |
| session_heartbeat_timer | 30s (HTTP) | **已删除** |
| message_poll_timer | 5s (HTTP) | 60s (兜底) |
| sync_timer | 300s | 不变 |
| sync_status_timer | 10s | 不变 |
| performance_monitor | 5s | 不变 |

### Phase 3: Web 前端 (React)

**文件: `web-parent/src/components/Layout/MainLayout.tsx`**
- 新增全局 WS 连接管理: `connectWebSocket()` 在 MainLayout 挂载时调用
- WS 连接跨页面共享，不再因页面切换断开

**文件: `web-parent/src/store/childrenStore.ts`**
- 新增 `child_session_ended` 消息处理: 标记孩子离线
- `connectWebSocket()`: 如果已有活跃连接则跳过 (防重复)
- `disconnectWebSocket()`: 清理心跳定时器
- 重连策略: 固定 5s → 指数退避 (5s → 7.5s → 11.25s → max 30s)

**文件: `web-parent/src/pages/Dashboard/index.tsx`**
- 移除独立 WS 管理代码
- HTTP 轮询从 10s 降为 60s

**文件: `web-parent/src/pages/Monitor/index.tsx`**
- 移除独立 WS 连接管理 (由 MainLayout 统一管理)
- HTTP 轮询从 5s 降为 30s
- WS 数据新鲜度阈值从 10s 提升到 15s

## 改造后的数据流

```
Desktop Client (PyQt6)
  │
  ├── WebSocket status_update (每5秒, 包含完整心跳数据)
  │     → Server 持久化到 DB
  │     → Server push child_status_update 给所有绑定家长
  │
  ├── WebSocket 接收 parent_message (实时推送)
  │
  ├── HTTP message poll (每60秒, 兜底)
  │
  └── HTTP batch sync (每5分钟, 离线数据同步)

Server (FastAPI)
  │
  ├── WebSocket child端: /ws/status/{user_id}
  │     接收: ping, status_update
  │     发送: pong, parent_message, alert, notification
  │
  ├── WebSocket parent端: /ws/parent/{parent_id}
  │     接收: ping, subscribe_child
  │     发送: pong, child_status_update, child_session_ended
  │
  └── HTTP REST (初始加载、统计查询、认证)

Web Frontend (React)
  │
  ├── WebSocket 由 MainLayout 全局管理
  │     接收: child_status_update, child_session_ended
  │
  ├── Dashboard HTTP poll (每60秒, 兜底)
  │
  └── Monitor HTTP poll (每30秒, 兜底)
```

## 验证方法

1. `cd server && python run_server.py` — 服务启动无报错
2. 浏览器 DevTools → Network → WS tab 查看连接状态
3. 启动学习会话 → 检查 WS 消息包含 posture_stats/focus_trend
4. 页面切换 Dashboard ↔ Monitor → WS 连接保持不断
5. 家长发消息 → 孩子端通过 WS 实时收到
6. 断网恢复 → WS 指数退避重连

## 保留的 HTTP 端点 (降级回退)

- `POST /sessions/heartbeat` — 休眠，不删除
- `GET /parent/children` — 初始加载 + 60s 兜底
- `GET /parent/children/{id}/current-status` — Monitor 30s 兜底
- `GET /messages/unread` — Client 60s 兜底
- 所有 `/auth/*`, `/settings/*`, `/statistics/*` — 非实时，保持 HTTP
