"""
WebSocket API端点
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Dict, Any
import json
import logging
from datetime import datetime

from app.database import get_db
from app.core.security import verify_token
from app.models.user import User
from app.models.session import StudySession
from app.models.event import BehaviorEvent

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter()


class ConnectionManager:
    """WebSocket连接管理器 — 分离 child/parent 双注册表"""

    def __init__(self):
        # 分离的连接注册表，避免 child/parent ID 冲突
        self.child_connections: Dict[int, WebSocket] = {}
        self.parent_connections: Dict[int, WebSocket] = {}

    async def connect(self, user_id: int, websocket: WebSocket, connection_type: str = "child"):
        """注册新连接"""
        registry = self._get_registry(connection_type)
        label = "孩子" if connection_type == "child" else "家长"

        # 如果用户已有连接，先断开旧连接
        if user_id in registry:
            logger.warning(f"{label} {user_id} 已有WebSocket连接，断开旧连接")
            try:
                await registry[user_id].close()
            except Exception as e:
                logger.error(f"关闭旧连接失败: {e}")

        registry[user_id] = websocket
        logger.info(f"[WS] {label} {user_id} 已连接 (在线: child={len(self.child_connections)}, parent={len(self.parent_connections)})")

    def disconnect(self, user_id: int, connection_type: str = "child"):
        """移除连接"""
        registry = self._get_registry(connection_type)
        label = "孩子" if connection_type == "child" else "家长"

        if user_id in registry:
            del registry[user_id]
            logger.info(f"[WS] {label} {user_id} 已断开 (在线: child={len(self.child_connections)}, parent={len(self.parent_connections)})")
        else:
            logger.warning(f"[WS] {label} {user_id} 不在活动连接列表中")

    async def send_message(self, user_id: int, message: Dict[str, Any], connection_type: str = "child") -> bool:
        """发送消息给指定用户"""
        registry = self._get_registry(connection_type)

        if user_id not in registry:
            logger.debug(f"[WS] 用户 {user_id}({connection_type}) 不在线，无法发送")
            return False

        try:
            await registry[user_id].send_json(message)
            logger.debug(f"[WS] 消息已发送给 {connection_type} {user_id}: type={message.get('type')}")
            return True
        except Exception as e:
            logger.error(f"[WS] 发送消息给 {connection_type} {user_id} 失败: {e}")
            return False

    async def send_to_child(self, child_id: int, message: Dict[str, Any]) -> bool:
        """发送消息给孩子端"""
        return await self.send_message(child_id, message, connection_type="child")

    async def send_to_parent(self, parent_id: int, message: Dict[str, Any]) -> bool:
        """发送消息给家长端"""
        return await self.send_message(parent_id, message, connection_type="parent")

    async def broadcast(self, message: Dict[str, Any], connection_type: str = "child", exclude_user: int = None):
        """广播消息给所有指定类型的连接"""
        registry = self._get_registry(connection_type)
        disconnected_users = []

        for user_id, websocket in registry.items():
            if exclude_user and user_id == exclude_user:
                continue
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"[WS] 广播消息给 {connection_type} {user_id} 失败: {e}")
                disconnected_users.append(user_id)

        for user_id in disconnected_users:
            self.disconnect(user_id, connection_type)

    def is_online(self, user_id: int, connection_type: str = "child") -> bool:
        """检查用户是否在线"""
        return user_id in self._get_registry(connection_type)

    def is_child_online(self, child_id: int) -> bool:
        """检查孩子是否在线"""
        return child_id in self.child_connections

    def is_parent_online(self, parent_id: int) -> bool:
        """检查家长是否在线"""
        return parent_id in self.parent_connections

    def get_online_count(self, connection_type: str = None) -> int:
        """获取在线用户数"""
        if connection_type == "child":
            return len(self.child_connections)
        elif connection_type == "parent":
            return len(self.parent_connections)
        return len(self.child_connections) + len(self.parent_connections)

    async def cleanup_stale_connections(self):
        """检查并清理失效连接"""
        for conn_type, registry in [("child", self.child_connections), ("parent", self.parent_connections)]:
            stale = []
            for user_id, ws in registry.items():
                try:
                    await ws.send_json({"type": "ping", "timestamp": datetime.utcnow().isoformat()})
                except Exception:
                    stale.append(user_id)
            for user_id in stale:
                self.disconnect(user_id, conn_type)
            if stale:
                logger.info(f"[WS] 清理了 {len(stale)} 个失效的 {conn_type} 连接")

    def _get_registry(self, connection_type: str) -> Dict[int, WebSocket]:
        """根据连接类型获取对应注册表"""
        if connection_type == "parent":
            return self.parent_connections
        return self.child_connections


# 创建全局连接管理器实例
connection_manager = ConnectionManager()


@router.websocket("/ws/status/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: str = Query(None),  # 保留URL参数作为向后兼容
    db: Session = Depends(get_db)
):
    """
    WebSocket状态上报端点

    Args:
        websocket: WebSocket连接
        user_id: 用户ID
        token: JWT Token（优先从header获取，fallback到URL参数或cookie）
        db: 数据库会话
    """
    # 【安全修复】优先级：Authorization header > cookie > URL参数
    auth_header = websocket.headers.get("authorization", "")

    if auth_header.startswith("Bearer "):
        token = auth_header[7:]  # 桌面客户端：Authorization header
    elif "auth_token" in websocket.cookies:
        token = websocket.cookies.get("auth_token")  # Web前端：Cookie
    elif token is None:
        # URL参数作为最后的向后兼容
        await websocket.accept()
        await websocket.close(code=1008, reason="Token验证失败：未提供认证信息")
        return

    # 验证Token
    try:
        logger.info(f"开始验证WebSocket连接: user_id={user_id}")
        token_data = verify_token(token)
        logger.info(f"Token验证成功，token_data={token_data}")
        username = token_data.get("sub")
        
        if not username:
            logger.error("Token中缺少用户名")
            # 先accept再close
            await websocket.accept()
            await websocket.close(code=1008, reason="Token验证失败")
            return
        
        # 根据用户名查找用户
        user = db.query(User).filter(User.username == username).first()
        if not user:
            logger.error(f"用户不存在: {username}")
            await websocket.accept()
            await websocket.close(code=1008, reason="用户不存在")
            return
        
        # 验证用户ID是否匹配
        if user.id != user_id:
            logger.error(f"用户ID不匹配: Token中的用户={username}(ID={user.id}), 请求的user_id={user_id}")
            await websocket.accept()
            await websocket.close(code=1008, reason="用户ID不匹配")
            return
        
        logger.info(f"用户 {username}(ID={user_id}) Token验证成功")
        
    except Exception as e:
        logger.error(f"Token验证失败: {e}")
        logger.error(f"Token内容: {token[:100]}...")
        import traceback
        logger.error(f"详细错误: {traceback.format_exc()}")
        await websocket.accept()
        await websocket.close(code=1008, reason="Token验证失败")
        return
    
    # 验证成功，接受连接
    await websocket.accept()
    await connection_manager.connect(user_id, websocket, connection_type="child")

    # 【修复】连接成功后主动推送状态给家长
    try:
        await push_child_connection_status(user_id, db, is_online=True)
    except Exception as e:
        logger.error(f"[WS] 推送孩子 {user_id} 上线状态失败: {e}")

    try:
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                await handle_message(user_id, message, db, websocket)
            except json.JSONDecodeError as e:
                logger.error(f"解析消息失败: {e}")
                await websocket.send_json({
                    "type": "error",
                    "message": "消息格式错误"
                })
            except Exception as e:
                logger.error(f"处理消息失败: {e}")
                await websocket.send_json({
                    "type": "error",
                    "message": f"处理消息失败: {str(e)}"
                })

    except WebSocketDisconnect:
        # 【修复】断开前推送离线状态给家长
        try:
            await push_child_connection_status(user_id, db, is_online=False)
        except Exception as e:
            logger.error(f"[WS] 推送孩子 {user_id} 离线状态失败: {e}")
        connection_manager.disconnect(user_id, connection_type="child")
        logger.info(f"[WS] 孩子 {user_id} 连接断开")
    except Exception as e:
        logger.error(f"[WS] 孩子 {user_id} 连接异常: {e}")
        # 【修复】断开前推送离线状态给家长
        try:
            await push_child_connection_status(user_id, db, is_online=False)
        except Exception as notify_error:
            logger.error(f"[WS] 推送孩子 {user_id} 离线状态失败: {notify_error}")
        connection_manager.disconnect(user_id, connection_type="child")


async def handle_message(
    user_id: int,
    message: Dict[str, Any],
    db: Session,
    websocket: WebSocket
):
    """
    处理接收到的消息
    
    Args:
        user_id: 用户ID
        message: 消息字典
        db: 数据库会话
        websocket: WebSocket连接
    """
    msg_type = message.get("type")

    if msg_type == "ping":
        # 心跳消息，返回pong
        await websocket.send_json({
            "type": "pong",
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.debug(f"用户 {user_id} 心跳")

        # 更新活跃会话的last_activity_time
        try:
            active_session = db.query(StudySession).filter(
                StudySession.user_id == user_id,
                StudySession.end_time == None
            ).order_by(desc(StudySession.start_time)).first()

            if active_session:
                active_session.last_activity_time = datetime.utcnow()
                db.commit()
                logger.debug(f"用户 {user_id} 更新活动时间")
        except Exception as e:
            logger.error(f"更新活动时间失败: {e}")
            db.rollback()

        # 心跳时推送状态给家长
        try:
            await push_status_to_parents(user_id, {}, db)
        except Exception as e:
            logger.error(f"心跳推送状态失败: {e}")

    elif msg_type == "status_update":
        # 状态更新消息
        await handle_status_update(user_id, message, db, websocket)

    elif msg_type == "subscribe_child":
        # 家长订阅特定孩子的状态
        child_id = message.get("data", {}).get("child_id")
        if child_id:
            await websocket.send_json({
                "type": "subscribed",
                "data": {"child_id": child_id, "status": "ok"}
            })
            logger.info(f"家长 {user_id} 订阅了孩子 {child_id} 的状态")

    else:
        logger.warning(f"未知消息类型: {msg_type}")


async def handle_status_update(
    user_id: int,
    message: Dict[str, Any],
    db: Session,
    websocket: WebSocket
):
    """
    处理状态更新消息 — 包含完整心跳数据持久化（替代 HTTP heartbeat）
    """
    try:
        data = message.get("data", {})
        session_id = data.get("session_id")

        # 查找活跃会话：优先用 local_session_id，回退到 user_id 查活跃会话
        session = None
        if session_id:
            session = db.query(StudySession).filter(
                StudySession.local_session_id == session_id,
                StudySession.user_id == user_id
            ).first()

        if not session:
            session = db.query(StudySession).filter(
                StudySession.user_id == user_id,
                StudySession.end_time == None
            ).order_by(desc(StudySession.start_time)).first()

        if not session:
            logger.warning(f"[WS] 用户 {user_id} 无活跃会话，跳过状态更新")
            return

        # === 核心：合并 heartbeat 数据持久化 ===
        session.last_activity_time = datetime.utcnow()

        focus_score = data.get("focus_score")
        if focus_score is not None:
            session.focus_score = float(focus_score)

        current_posture = data.get("current_posture")
        if current_posture is not None:
            session.current_posture = current_posture

        realtime_focus = data.get("realtime_focus")
        if realtime_focus is not None:
            session.realtime_focus = float(realtime_focus)

        average_focus = data.get("average_focus")
        if average_focus is not None:
            session.focus_score = float(average_focus)

        posture_stats = data.get("posture_stats")
        # 【修复】使用 is not None 检查，支持空字典 {} 正确持久化
        if posture_stats is not None and hasattr(session, 'set_posture_stats'):
            session.set_posture_stats(posture_stats)

        focus_trend = data.get("focus_trend")
        # 【修复】使用 is not None 检查，支持空列表 [] 正确持久化
        if focus_trend is not None and hasattr(session, 'set_focus_trend'):
            session.set_focus_trend(focus_trend)

        # 记录行为事件
        alert_events = data.get("alert_events", [])
        for event in alert_events:
            behavior_event = BehaviorEvent(
                session_id=session.id,
                event_type=event.get("event_type", "unknown"),
                severity=event.get("severity", "low"),
                duration=event.get("duration", 0),
                timestamp=datetime.fromisoformat(event.get("timestamp", datetime.utcnow().isoformat()))
            )
            db.add(behavior_event)

        db.commit()

        logger.info(f"[WS] 用户 {user_id} 状态已更新: focus={focus_score}, posture={current_posture}, events={len(alert_events)}")

        # 将实时状态推送给所有绑定的家长
        await push_status_to_parents(user_id, data, db)

        # 检测异常并推送提醒
        await check_and_push_alerts(user_id, data, websocket)

    except Exception as e:
        logger.error(f"[WS] 处理状态更新失败: {e}")
        db.rollback()
        raise


async def check_and_push_alerts(
    user_id: int,
    data: Dict[str, Any],
    websocket: WebSocket
):
    """
    检测异常并推送提醒
    
    Args:
        user_id: 用户ID
        data: 状态数据
        websocket: WebSocket连接
    """
    # 检测低专注度
    focus_score = data.get("focus_score", 100)
    if focus_score < 50:
        await websocket.send_json({
            "type": "alert",
            "alert_type": "low_focus",
            "message": f"专注度较低({focus_score:.1f}%)，建议休息一下",
            "severity": "medium",
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"推送低专注度提醒给用户 {user_id}")
    
    # 检测持续异常行为
    alert_events = data.get("alert_events", [])
    
    # 统计事件类型
    event_counts = {}
    for event in alert_events:
        event_type = event.get("event_type")
        if event_type:
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
    
    # 检测持续低头
    if event_counts.get("head_down", 0) >= 3:
        await websocket.send_json({
            "type": "alert",
            "alert_type": "posture_warning",
            "message": "检测到持续低头，请调整坐姿",
            "severity": "high",
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"推送姿态警告给用户 {user_id}")
    
    # 检测持续离座
    if event_counts.get("away", 0) >= 2:
        await websocket.send_json({
            "type": "notification",
            "message": "检测到离开座位，记得回来继续学习哦",
            "severity": "low",
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"推送离座提醒给用户 {user_id}")


@router.websocket("/ws/parent/{parent_id}")
async def websocket_parent_endpoint(
    websocket: WebSocket,
    parent_id: int,
    token: str = Query(None),  # 保留URL参数作为向后兼容
    db: Session = Depends(get_db)
):
    """
    家长端WebSocket连接端点

    家长连接后自动订阅所有绑定孩子的状态更新

    Args:
        websocket: WebSocket连接
        parent_id: 家长用户ID
        token: JWT Token（优先从header获取）
        db: 数据库会话
    """
    # 【安全修复】优先从Authorization header获取token
    auth_header = websocket.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
    elif token is None:
        await websocket.accept()
        await websocket.close(code=1008, reason="Token验证失败：未提供认证信息")
        return

    # 验证Token
    try:
        logger.info(f"[家长WebSocket] 开始验证: parent_id={parent_id}")
        token_data = verify_token(token)
        username = token_data.get("sub")

        if not username:
            logger.error("[家长WebSocket] Token中缺少用户名")
            await websocket.accept()
            await websocket.close(code=1008, reason="Token验证失败")
            return

        # 验证用户
        user = db.query(User).filter(User.username == username).first()
        if not user or user.id != parent_id:
            logger.error(f"[家长WebSocket] 用户验证失败")
            await websocket.accept()
            await websocket.close(code=1008, reason="用户验证失败")
            return

        logger.info(f"[家长WebSocket] 用户 {username}(ID={parent_id}) 验证成功")

    except Exception as e:
        logger.error(f"[家长WebSocket] Token验证失败: {e}")
        await websocket.accept()
        await websocket.close(code=1008, reason="Token验证失败")
        return

    # 接受连接
    await websocket.accept()
    await connection_manager.connect(parent_id, websocket, connection_type="parent")

    # 查询绑定的孩子
    from app.models.parent_child import ParentChild
    bindings = db.query(ParentChild).filter(
        ParentChild.parent_id == parent_id
    ).all()

    child_ids = [b.child_id for b in bindings]
    logger.info(f"[WS] 家长 {parent_id} 订阅孩子: {child_ids}")

    # 发送初始状态
    await websocket.send_json({
        "type": "connected",
        "data": {
            "parent_id": parent_id,
            "subscribed_children": child_ids
        }
    })

    # 推送所有孩子的当前状态
    logger.info(f"[WS] 开始推送 {len(child_ids)} 个孩子的状态")
    for child_id in child_ids:
        try:
            logger.info(f"[WS] 推送孩子 {child_id} 的状态...")
            await push_status_to_parents(child_id, {}, db)
            logger.info(f"[WS] 孩子 {child_id} 状态推送完成")
        except Exception as e:
            logger.error(f"[WS] 推送孩子 {child_id} 初始状态失败: {e}")
            import traceback
            logger.error(f"[WS] 详细错误: {traceback.format_exc()}")

    # 开始消息循环
    logger.info(f"[WS] 家长 {parent_id} 进入消息循环")

    try:
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                msg_type = message.get("type")

                if msg_type == "ping":
                    await websocket.send_json({
                        "type": "pong",
                        "timestamp": datetime.utcnow().isoformat()
                    })

                elif msg_type == "subscribe_child":
                    child_id = message.get("data", {}).get("child_id")
                    if child_id:
                        await websocket.send_json({
                            "type": "subscribed",
                            "data": {"child_id": child_id}
                        })

                else:
                    logger.warning(f"[WS] 家长 {parent_id} 未知消息类型: {msg_type}")

            except json.JSONDecodeError as e:
                logger.error(f"[WS] 家长消息解析失败: {e}")
            except Exception as e:
                logger.error(f"[WS] 家长消息处理失败: {e}")

    except WebSocketDisconnect:
        connection_manager.disconnect(parent_id, connection_type="parent")
        logger.info(f"[WS] 家长 {parent_id} 断开连接")
    except Exception as e:
        logger.error(f"[WS] 家长 {parent_id} 连接异常: {e}")
        connection_manager.disconnect(parent_id, connection_type="parent")


async def push_child_connection_status(child_id: int, db: Session, is_online: bool):
    """
    推送孩子连接状态变化给所有绑定的家长（主动通知机制）

    当孩子的WebSocket连接状态发生变化时（上线/下线），主动通知所有绑定的家长。

    【重要】is_online 参数反映的是 WebSocket 连接状态，不是会话状态！
    - is_online=True: 孩子的 WebSocket 已连接
    - is_online=False: 孩子的 WebSocket 已断开

    这解决了 Monitor 页面状态不稳定的问题：之前 is_online 基于会话状态，
    导致会话结束后 WebSocket 仍在线但 is_online=False，Monitor 错误地切换到 HTTP。

    Args:
        child_id: 孩子用户ID
        db: 数据库会话
        is_online: WebSocket 连接是否在线
    """
    try:
        from app.models.parent_child import ParentChild
        from app.models.user import User

        bindings = db.query(ParentChild).filter(
            ParentChild.child_id == child_id
        ).all()

        if not bindings:
            logger.debug(f"[push_child_connection_status] 孩子 {child_id} 无绑定家长")
            return

        # 获取孩子信息
        child = db.query(User).filter(User.id == child_id).first()
        if not child:
            logger.warning(f"[push_child_connection_status] 孩子 {child_id} 不存在")
            return

        # 【关键修复】is_online 只反映 WebSocket 连接状态，不是会话状态
        # 无论是否有活跃会话，只要连接在线 is_online 就是 True
        ws_online = is_online  # 这是 WebSocket 连接状态

        # 获取会话数据（用于显示学习统计）
        session = None
        last_session = None
        if ws_online:
            # 孩子在线，查找活跃会话
            session = db.query(StudySession).filter(
                StudySession.user_id == child_id,
                StudySession.end_time == None
            ).order_by(desc(StudySession.start_time)).first()
        else:
            # 孩子离线，查找最近结束的会话
            last_session = db.query(StudySession).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).order_by(desc(StudySession.end_time)).first()

        # 【关键修复】is_online 始终反映 WebSocket 连接状态
        # 不再基于会话状态判断！
        if session:
            # 有活跃会话
            message = {
                "type": "child_status_update",
                "data": {
                    "child_id": child_id,
                    "child_username": child.username,
                    "child_nickname": child.nickname,
                    "is_online": ws_online,  # WebSocket 连接状态
                    "realtime_focus": session.realtime_focus or 0,
                    "average_focus": session.focus_score or 0,
                    "current_posture": session.current_posture or "未检测",
                    "posture_distribution": session.get_posture_stats(),
                    "focus_trend": session.get_focus_trend(),
                    "session_duration": int((datetime.utcnow() - session.start_time).total_seconds()),
                    "recent_alerts": [],
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        else:
            # 无活跃会话或已离线，但 is_online 仍然反映连接状态
            message = {
                "type": "child_status_update",
                "data": {
                    "child_id": child_id,
                    "child_username": child.username,
                    "child_nickname": child.nickname,
                    "is_online": ws_online,  # WebSocket 连接状态（即使没有会话）
                    "realtime_focus": 0,
                    "average_focus": 0,
                    "current_posture": "未检测" if ws_online else "离线",
                    "posture_distribution": {},
                    "focus_trend": [],
                    "session_duration": 0,
                    "last_update": last_session.end_time.isoformat() if last_session else None,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }

        # 推送给所有家长
        status_text = "上线" if is_online else "离线"
        logger.info(f"[push_child_connection_status] 推送孩子 {child_id} {status_text}状态给 {len(bindings)} 个家长, is_online={ws_online}")
        for binding in bindings:
            try:
                success = await connection_manager.send_to_parent(binding.parent_id, message)
                if success:
                    logger.info(f"✓ 已通知家长 {binding.parent_id}: 孩子 {child_id} {status_text}, is_online={ws_online}")
                else:
                    logger.warning(f"✗ 家长 {binding.parent_id} 不在线，无法通知")
            except Exception as e:
                logger.error(f"通知家长 {binding.parent_id} 失败: {e}")

    except Exception as e:
        logger.error(f"推送孩子连接状态失败: {e}")


async def push_status_to_parents(child_id: int, status_data: Dict[str, Any], db: Session):
    """
    将孩子的实时学习状态推送给所有绑定的家长

    Args:
        child_id: 孩子用户ID
        status_data: 状态数据 (focus_score, posture 等)
        db: 数据库会话
    """
    try:
        from app.models.parent_child import ParentChild

        bindings = db.query(ParentChild).filter(
            ParentChild.child_id == child_id
        ).all()

        if not bindings:
            logger.debug(f"[push_status_to_parents] 孩子 {child_id} 无绑定家长")
            return

        # 获取孩子信息
        child = db.query(User).filter(User.id == child_id).first()
        if not child:
            logger.warning(f"[push_status_to_parents] 孩子 {child_id} 不存在")
            return

        # 查找活跃会话
        session = db.query(StudySession).filter(
            StudySession.user_id == child_id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        logger.info(f"[push_status_to_parents] 孩子 {child_id} 活跃会话: {session}")
        if session:
            logger.info(f"  会话ID: {session.id}, 开始时间: {session.start_time}, 结束时间: {session.end_time}")

        # 构建消息
        if session:
            # 【修复】获取最近的异常事件（用于实时异常状态显示）
            recent_events = db.query(BehaviorEvent).filter(
                BehaviorEvent.session_id == session.id
            ).order_by(desc(BehaviorEvent.timestamp)).limit(10).all()

            recent_alerts = []
            for event in recent_events:
                # 【修复】BehaviorEvent 没有 description 字段，直接使用 event_type 作为消息
                recent_alerts.append({
                    "id": event.id,
                    "type": event.event_type,
                    "message": event.event_type,
                    "timestamp": event.timestamp.isoformat() if hasattr(event.timestamp, 'isoformat') else str(event.timestamp),
                    "severity": event.severity or "medium"
                })

            # 有活跃会话，推送在线状态
            message = {
                "type": "child_status_update",
                "data": {
                    "child_id": child_id,
                    "child_username": child.username,
                    "child_nickname": child.nickname,
                    "is_online": True,
                    "realtime_focus": session.realtime_focus or 0,
                    "average_focus": session.focus_score or 0,
                    "current_posture": session.current_posture or "未检测",
                    "posture_distribution": session.get_posture_stats(),
                    "focus_trend": session.get_focus_trend(),
                    "session_duration": int((datetime.utcnow() - session.start_time).total_seconds()),
                    "recent_alerts": recent_alerts,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        else:
            # 无活跃会话，推送离线状态
            # 查找最近的已完成会话
            last_session = db.query(StudySession).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).order_by(desc(StudySession.end_time)).first()

            message = {
                "type": "child_status_update",
                "data": {
                    "child_id": child_id,
                    "child_username": child.username,
                    "child_nickname": child.nickname,
                    "is_online": False,
                    "realtime_focus": 0,
                    "average_focus": 0,
                    "current_posture": "未检测",
                    "posture_distribution": {},
                    "focus_trend": [],
                    "session_duration": 0,
                    "last_update": last_session.end_time.isoformat() if last_session else None,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }

        # 推送给所有家长（使用 parent 注册表）
        logger.info(f"[push_status_to_parents] 准备推送状态给 {len(bindings)} 个家长")
        for binding in bindings:
            try:
                success = await connection_manager.send_to_parent(binding.parent_id, message)
                if success:
                    logger.info(f"✓ 推送状态给家长 {binding.parent_id}: is_online={message['data']['is_online']}")
                else:
                    logger.warning(f"✗ 家长 {binding.parent_id} 不在线，跳过推送")
            except Exception as e:
                logger.error(f"推送失败: {e}")

    except Exception as e:
        logger.error(f"推送实时状态给家长失败: {e}")


# 导出连接管理器供其他模块使用
__all__ = ["router", "connection_manager"]


@router.get("/debug/connections")
async def debug_connections():
    """调试端点：查看当前WebSocket连接状态"""
    return {
        "child_online": list(connection_manager.child_connections.keys()),
        "parent_online": list(connection_manager.parent_connections.keys()),
        "child_count": len(connection_manager.child_connections),
        "parent_count": len(connection_manager.parent_connections),
        "total_count": connection_manager.get_online_count(),
    }
