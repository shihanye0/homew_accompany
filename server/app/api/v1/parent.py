"""
家长端API
"""

from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging

from ...database import get_db
from ...models.user import User
from ...models.session import StudySession
from ...models.event import BehaviorEvent
from ...models.statistics import DailyStatistics
from ...models.parent_child import ParentChild
from ...models.message import Message
from ...schemas.user import UserResponse
from ...utils.timezone import to_iso_local
from .auth import get_current_active_user
from .websocket import connection_manager

router = APIRouter()
logger = logging.getLogger(__name__)


# Pydantic 模型
class BindChildRequest(BaseModel):
    child_username: str


class SendMessageRequest(BaseModel):
    message: str
    message_type: str = "text"


@router.post("/bind-child")
async def bind_child(
    request: BindChildRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    绑定孩子账号
    """
    # 查找孩子用户
    child = db.query(User).filter(User.username == request.child_username).first()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未找到该用户名的孩子账号"
        )
    
    # 不能绑定自己
    if child.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能绑定自己的账号"
        )
    
    # 检查是否已经绑定
    existing = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child.id
        )
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已经绑定过该孩子"
        )
    
    # 创建绑定关系
    parent_child = ParentChild(
        parent_id=current_user.id,
        child_id=child.id,
        relationship_type="parent"
    )
    db.add(parent_child)
    db.commit()
    db.refresh(parent_child)
    
    return {
        "status": "success",
        "message": "绑定成功",
        "data": {
            "child_id": child.id,
            "child_username": child.username,
            "child_nickname": child.nickname
        }
    }


@router.delete("/unbind-child/{child_id}")
async def unbind_child(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    解绑孩子账号
    """
    # 查找绑定关系
    parent_child = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not parent_child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未找到绑定关系"
        )
    
    db.delete(parent_child)
    db.commit()
    
    return {
        "status": "success",
        "message": "解绑成功"
    }


@router.get("/children")
async def get_children(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取家长关联的孩子列表

    在线状态判断：基于会话活动时间（last_activity_time）
    - 如果最近60秒内有心跳更新，则认为在线（心跳间隔15秒）
    - 不再依赖WebSocket连接状态
    """
    try:
        # 查询已绑定的孩子
        bindings = db.query(ParentChild).filter(
            ParentChild.parent_id == current_user.id
        ).all()
        
        if not bindings:
            return []
        
        child_ids = [b.child_id for b in bindings]
        children = db.query(User).filter(User.id.in_(child_ids)).all()
        
        # 构建响应数据，包含在线状态
        result = []
        for child in children:
            # 获取活跃会话信息
            active_session = db.query(StudySession).filter(
                StudySession.user_id == child.id,
                StudySession.end_time == None
            ).order_by(desc(StudySession.start_time)).first()

            # 在线状态判断: WebSocket连接优先，last_activity_time作为fallback
            is_online = False
            try:
                # 优先检查WebSocket连接
                is_online = connection_manager.is_child_online(child.id)

                if not is_online:
                    # WebSocket未连接时，回退到心跳时间判断
                    if active_session and active_session.last_activity_time:
                        time_diff = (datetime.utcnow() - active_session.last_activity_time).total_seconds()
                        is_online = time_diff < 60
                    elif active_session:
                        is_online = True
            except Exception:
                is_online = False

            last_update = None
            if active_session and active_session.last_activity_time:
                last_update = to_iso_local(active_session.last_activity_time)
            elif active_session:
                last_update = to_iso_local(active_session.start_time)

            result.append({
                "id": child.id,
                "username": child.username,
                "nickname": child.nickname,
                "phone": child.phone,
                "is_active": child.is_active,
                "created_at": to_iso_local(child.created_at),
                "is_online": is_online,
                "last_update": last_update,
                "realtime_focus": active_session.realtime_focus if active_session else 0,
                "average_focus": active_session.focus_score if active_session else 0,
                "current_posture": active_session.current_posture if active_session else None,
            })

        return result
    except Exception as e:
        print(f"[错误] 获取孩子列表失败: {e}")
        return []


@router.get("/children/{child_id}/current-status")
async def get_child_current_status(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子当前学习状态（包含实时专注度和姿态统计）
    
    在线状态判断：基于会话活动时间（last_activity_time）
    - 如果最近60秒内有心跳更新，则认为在线（心跳间隔15秒）
    
    返回数据包含:
    - 实时专注度 (1分钟)
    - 平均专注度 (5分钟)
    - 当前姿态
    - 姿态统计分布
    - 专注度趋势
    """
    # 离线默认响应
    offline_response = {
        "is_online": False,
        "realtime_focus": 0,
        "average_focus": 0,
        "current_focus_score": 0,
        "current_posture": "离线",
        "posture_distribution": {},
        "focus_trend": [],
        "session_duration": 0,
        "recent_alerts": []
    }
    
    try:
        # 检查孩子是否存在
        child = db.query(User).filter(User.id == child_id).first()
        if not child:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="孩子不存在"
            )

        # 查找最近的未结束会话（不在SQL中限制last_activity_time，避免NULL被过滤）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == child_id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            return offline_response

        # 在线状态判断: WebSocket连接优先
        is_online = connection_manager.is_child_online(child_id)

        if not is_online:
            # WebSocket未连接时，回退到心跳时间判断
            if active_session.last_activity_time:
                time_diff = (datetime.utcnow() - active_session.last_activity_time).total_seconds()
                is_online = time_diff < 90  # 放宽到90秒，容忍网络延迟
                # 增加日志
                logger.info(f"[在线判断] 用户{child_id} WebSocket离线，心跳时间差={time_diff:.1f}秒，判定={'在线' if is_online else '离线'}")
            else:
                is_online = True
                logger.warning(f"[在线判断] 用户{child_id} last_activity_time为空，默认在线")

        if not is_online:
            # 会话存在但心跳超时，返回历史数据但标记为离线
            duration = (datetime.utcnow() - active_session.start_time).total_seconds()
            return {
                "is_online": False,
                "realtime_focus": active_session.realtime_focus or 0,
                "average_focus": active_session.focus_score or 0,
                "current_focus_score": active_session.focus_score or 0,
                "current_posture": active_session.current_posture or "未检测",
                "posture_distribution": active_session.get_posture_stats(),
                "focus_trend": active_session.get_focus_trend(),
                "session_duration": max(0, int(duration)),
                "recent_alerts": [],
                "last_update": to_iso_local(active_session.last_activity_time),
                "heartbeat_stale": True
            }

        # 计算会话时长
        duration = (datetime.utcnow() - active_session.start_time).total_seconds()
        
        # 获取最近的异常事件（最近10条）
        recent_events = db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == active_session.id
        ).order_by(desc(BehaviorEvent.timestamp)).limit(10).all()
        
        # 格式化异常事件
        alerts = []
        for event in recent_events:
            alerts.append({
                "id": event.id,
                "type": event.event_type,
                "message": event.description or event.event_type,
                "timestamp": to_iso_local(event.timestamp),
                "severity": event.severity or "medium"
            })
        
        return {
            "is_online": True,
            "realtime_focus": active_session.realtime_focus or 0,
            "average_focus": active_session.focus_score or 0,
            "current_focus_score": active_session.focus_score or 0,
            "current_posture": active_session.current_posture or "未检测",
            "posture_distribution": active_session.get_posture_stats(),
            "focus_trend": active_session.get_focus_trend(),
            "session_duration": int(duration),
            "recent_alerts": alerts,
            "last_update": to_iso_local(active_session.last_activity_time)
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[错误] 获取孩子当前状态失败 (child_id={child_id}): {e}")
        print(traceback.format_exc())
        # 数据库异常时返回离线状态而非500
        return offline_response


@router.get("/children/{child_id}/today-summary")
async def get_child_today_summary(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子今日学习总结
    使用北京时间(UTC+8)作为"今日"的判断基准，与客户端保持一致
    只统计medium和high严重度的异常事件
    """
    from ...utils.timezone import get_beijing_time, local_to_utc

    # 检查孩子是否存在
    child = db.query(User).filter(User.id == child_id).first()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在"
        )

    # 使用北京时间作为"今日"基准（与客户端一致）
    today = get_beijing_time().date()

    # 计算今日的UTC时间范围（北京时间00:00 = UTC前一天16:00）
    today_start_local = datetime.combine(today, datetime.min.time())
    today_end_local = datetime.combine(today, datetime.max.time())
    today_start_utc = local_to_utc(today_start_local)
    today_end_utc = local_to_utc(today_end_local)

    # 获取今日统计数据
    today_stats = db.query(DailyStatistics).filter(
        DailyStatistics.user_id == child_id,
        func.date(DailyStatistics.date) == today
    ).first()

    if not today_stats:
        return {
            "date": today.isoformat(),
            "total_duration": 0,
            "avg_focus_score": 0,
            "total_sessions": 0,
            "total_alerts": 0,
            "alert_breakdown": {}
        }

    # 获取今日所有会话（使用UTC时间范围查询）
    # 同时覆盖可能存在的历史北京时间数据（扩大范围+8小时）
    from ...utils.timezone import CHINA_TIMEZONE_OFFSET
    extended_end_utc = today_end_utc + CHINA_TIMEZONE_OFFSET
    today_sessions = db.query(StudySession).filter(
        StudySession.user_id == child_id,
        StudySession.start_time >= today_start_utc,
        StudySession.start_time <= extended_end_utc
    ).all()

    # 去重：如果存在 local_session_id 相同的重复会话，只保留一条
    seen_local_ids = set()
    unique_sessions = []
    for session in today_sessions:
        if session.local_session_id:
            if session.local_session_id in seen_local_ids:
                continue
            seen_local_ids.add(session.local_session_id)
        unique_sessions.append(session)

    # 统计异常事件（只统计medium和high严重度，与客户端一致）
    alert_breakdown = {}
    for session in unique_sessions:
        events = db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id == session.id,
            BehaviorEvent.severity.in_(['medium', 'high'])
        ).all()

        for event in events:
            event_type = event.event_type
            alert_breakdown[event_type] = alert_breakdown.get(event_type, 0) + 1

    return {
        "date": today.isoformat(),
        "total_duration": today_stats.total_duration,
        "avg_focus_score": today_stats.avg_focus_score,
        "total_sessions": len(unique_sessions),
        "total_alerts": sum(alert_breakdown.values()),
        "alert_breakdown": alert_breakdown
    }


@router.get("/children/{child_id}/week-summary")
async def get_child_week_summary(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子本周学习总结
    """
    # 检查孩子是否存在
    child = db.query(User).filter(User.id == child_id).first()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在"
        )
    
    # 获取本周日期范围
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=today.weekday())  # 本周一
    week_end = week_start + timedelta(days=6)  # 本周日
    
    # 获取本周统计数据
    week_stats = db.query(DailyStatistics).filter(
        DailyStatistics.user_id == child_id,
        func.date(DailyStatistics.date) >= week_start,
        func.date(DailyStatistics.date) <= week_end
    ).order_by(DailyStatistics.date).all()
    
    # 构建每日数据
    daily_data = []
    total_duration = 0
    total_focus_score = 0
    
    for stat in week_stats:
        daily_data.append({
            "date": stat.date.isoformat(),
            "total_duration": stat.total_duration,
            "avg_focus_score": stat.avg_focus_score,
            "alert_count": 0  # TODO: 从事件表统计
        })
        total_duration += stat.total_duration
        total_focus_score += stat.avg_focus_score
    
    avg_focus_score = total_focus_score / len(week_stats) if week_stats else 0
    
    return {
        "week_start": week_start.isoformat(),
        "daily_data": daily_data,
        "total_duration": total_duration,
        "avg_focus_score": avg_focus_score
    }


@router.post("/children/{child_id}/send-message")
async def send_message_to_child(
    child_id: int,
    request: SendMessageRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    给孩子发送鼓励消息
    
    消息会保存到数据库，孩子端通过轮询获取（每5秒）
    不再使用WebSocket实时推送
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子，无法发送消息"
        )
    
    # 检查孩子是否存在
    child = db.query(User).filter(User.id == child_id).first()
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孩子不存在"
        )
    
    # 检查孩子是否在线（基于会话活动时间，60秒内有心跳）
    active_session = db.query(StudySession).filter(
        StudySession.user_id == child_id,
        StudySession.end_time == None,
        StudySession.last_activity_time >= datetime.utcnow() - timedelta(seconds=60)
    ).first()
    
    is_online = active_session is not None
    
    # 创建消息记录
    message = Message(
        from_user_id=current_user.id,
        to_user_id=child_id,
        message_type=request.message_type,
        content=request.message,
        is_read=False  # 默认未读
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    
    logger.info(f"[消息发送] 家长 {current_user.id} -> 孩子 {child_id}: {request.message}")

    # 尝试通过 WebSocket 推送消息给孩子（替代轮询）
    delivery_method = "polling"
    if connection_manager.is_child_online(child_id):
        ws_success = await connection_manager.send_to_child(child_id, {
            "type": "parent_message",
            "data": {
                "id": message.id,
                "from_user_id": current_user.id,
                "from_nickname": current_user.nickname or current_user.username,
                "content": request.message,
                "message_type": request.message_type,
                "timestamp": to_iso_local(message.created_at)
            }
        })
        if ws_success:
            delivery_method = "websocket"
            logger.info(f"[消息发送] 已通过WebSocket推送给孩子 {child_id}")
        else:
            logger.warning(f"[消息发送] WebSocket推送失败，孩子将通过轮询获取")
    else:
        logger.info(f"[消息发送] 孩子 {child_id} 离线，消息已保存待上线获取")

    return {
        "status": "success",
        "message": "消息已发送" if is_online else "消息已保存（孩子离线，上线后将收到）",
        "data": {
            "message_id": message.id,
            "from_user_id": current_user.id,
            "to_user_id": child_id,
            "content": request.message,
            "is_online": is_online,
            "is_read": message.is_read,
            "timestamp": to_iso_local(message.created_at),
            "delivery_method": delivery_method
        }
    }


@router.get("/children/{child_id}/messages")
async def get_child_messages(
    child_id: int,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取与孩子的消息记录
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    # 查询消息（双向）
    messages = db.query(Message).filter(
        ((Message.from_user_id == current_user.id) & (Message.to_user_id == child_id)) |
        ((Message.from_user_id == child_id) & (Message.to_user_id == current_user.id))
    ).order_by(desc(Message.created_at)).limit(limit).all()
    
    return {
        "status": "success",
        "data": [
            {
                "id": msg.id,
                "from_user_id": msg.from_user_id,
                "to_user_id": msg.to_user_id,
                "message_type": msg.message_type,
                "content": msg.content,
                "is_read": msg.is_read,
                "created_at": to_iso_local(msg.created_at),
                "read_at": to_iso_local(msg.read_at) if msg.read_at else None
            }
            for msg in messages
        ]
    }


@router.get("/children/{child_id}/calendar")
async def get_child_calendar(
    child_id: int,
    year: int,
    month: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的学习日历数据
    
    Args:
        child_id: 孩子ID
        year: 年份
        month: 月份 (1-12)
    
    Returns:
        该月每天的学习数据
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    # 计算月份的日期范围
    from calendar import monthrange
    _, last_day = monthrange(year, month)
    start_date = datetime(year, month, 1).date()
    end_date = datetime(year, month, last_day).date()
    
    # 查询该月的每日统计
    stats = db.query(DailyStatistics).filter(
        DailyStatistics.user_id == child_id,
        func.date(DailyStatistics.date) >= start_date,
        func.date(DailyStatistics.date) <= end_date
    ).all()
    
    # 构建日历数据
    calendar_data = []
    for stat in stats:
        # 查询当天的会话数
        session_count = db.query(StudySession).filter(
            StudySession.user_id == child_id,
            func.date(StudySession.start_time) == stat.date
        ).count()
        
        calendar_data.append({
            "date": stat.date.isoformat(),
            "total_duration": stat.total_duration,
            "avg_focus_score": stat.avg_focus_score,
            "session_count": session_count,
            "has_data": True
        })
    
    return {
        "status": "success",
        "data": calendar_data
    }


@router.get("/children/{child_id}/unread-messages")
async def get_child_unread_messages(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取发送给孩子的未读消息
    
    Args:
        child_id: 孩子ID
    
    Returns:
        未读消息列表
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    # 查询未读消息
    unread_messages = db.query(Message).filter(
        Message.to_user_id == child_id,
        Message.from_user_id == current_user.id,
        Message.is_read == False
    ).order_by(desc(Message.created_at)).all()
    
    return {
        "status": "success",
        "data": [
            {
                "id": msg.id,
                "from_user_id": msg.from_user_id,
                "content": msg.content,
                "message_type": msg.message_type,
                "is_read": msg.is_read,  # 改为is_read
                "created_at": to_iso_local(msg.created_at)
            }
            for msg in unread_messages
        ]
    }


@router.get("/children/{child_id}/behavior-analysis")
async def get_child_behavior_analysis(
    child_id: int,
    days: int = 7,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的异常行为分析
    
    Args:
        child_id: 孩子ID
        days: 分析天数（默认7天）
    
    Returns:
        异常行为分析数据
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    # 计算日期范围
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # 获取异常行为类型分布
    type_distribution_query = db.query(
        BehaviorEvent.event_type,
        func.count(BehaviorEvent.id).label('count')
    ).join(
        StudySession, BehaviorEvent.session_id == StudySession.id
    ).filter(
        StudySession.user_id == child_id,
        BehaviorEvent.timestamp >= start_date
    ).group_by(BehaviorEvent.event_type).all()
    
    # 转换为中文标签
    type_labels = {
        'head_down': '低头',
        'laying_down': '趴桌',
        'looking_around': '东张西望',
        'looking_away': '看向别处',
        'touching_face': '摸脸',
        'phone_usage': '使用手机',
        'leaving_seat': '离开座位',
        'no_face': '未检测到人脸',
        'unknown': '未知'
    }
    
    type_distribution = {}
    total_count = 0
    for event_type, count in type_distribution_query:
        label = type_labels.get(event_type, event_type)
        type_distribution[label] = count
        total_count += count
    
    # 获取Top 5异常行为
    top_behaviors = []
    for event_type, count in sorted(type_distribution_query, key=lambda x: x[1], reverse=True)[:5]:
        label = type_labels.get(event_type, event_type)
        percentage = (count / total_count * 100) if total_count > 0 else 0
        
        # 获取平均持续时间
        avg_duration_query = db.query(
            func.avg(BehaviorEvent.duration).label('avg_duration')
        ).join(
            StudySession, BehaviorEvent.session_id == StudySession.id
        ).filter(
            StudySession.user_id == child_id,
            BehaviorEvent.event_type == event_type,
            BehaviorEvent.timestamp >= start_date
        ).first()
        
        avg_duration = avg_duration_query[0] if avg_duration_query and avg_duration_query[0] else 0
        
        top_behaviors.append({
            'type': label,
            'count': count,
            'percentage': round(percentage, 1),
            'avg_duration': round(avg_duration, 1)
        })
    
    # 获取每日趋势
    daily_trend = db.query(
        func.date(BehaviorEvent.timestamp).label('date'),
        func.count(BehaviorEvent.id).label('count')
    ).join(
        StudySession, BehaviorEvent.session_id == StudySession.id
    ).filter(
        StudySession.user_id == child_id,
        BehaviorEvent.timestamp >= start_date
    ).group_by(func.date(BehaviorEvent.timestamp)).order_by('date').all()
    
    daily_data = [
        {
            'date': date.isoformat() if isinstance(date, datetime) else date,
            'count': count
        }
        for date, count in daily_trend
    ]
    
    return {
        "status": "success",
        "data": {
            "total_count": total_count,
            "type_distribution": type_distribution,
            "top_behaviors": top_behaviors,
            "daily_trend": daily_data,
            "period_days": days
        }
    }


@router.get("/children/{child_id}/achievements")
async def get_child_achievements(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的学习成就
    
    Args:
        child_id: 孩子ID
    
    Returns:
        学习成就列表
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    # 定义成就列表（与Qt客户端保持一致）
    achievements = [
        # 时长成就
        {"id": "duration_1h", "name": "初学者", "description": "累计学习1小时", "category": "时长", "icon": "⏱️", "points": 10, "target": 3600},
        {"id": "duration_10h", "name": "勤奋学习者", "description": "累计学习10小时", "category": "时长", "icon": "📚", "points": 50, "target": 36000},
        {"id": "duration_50h", "name": "学习达人", "description": "累计学习50小时", "category": "时长", "icon": "🎓", "points": 200, "target": 180000},
        {"id": "duration_100h", "name": "学习大师", "description": "累计学习100小时", "category": "时长", "icon": "👑", "points": 500, "target": 360000},
        
        # 连续成就
        {"id": "streak_3d", "name": "三日坚持", "description": "连续学习3天", "category": "连续", "icon": "🔥", "points": 30, "target": 3},
        {"id": "streak_7d", "name": "一周坚持", "description": "连续学习7天", "category": "连续", "icon": "💪", "points": 70, "target": 7},
        {"id": "streak_30d", "name": "月度坚持", "description": "连续学习30天", "category": "连续", "icon": "🏆", "points": 300, "target": 30},
        
        # 专注成就
        {"id": "focus_90", "name": "专注之星", "description": "单次学习专注度达到90%", "category": "专注", "icon": "⭐", "points": 40, "target": 90},
        {"id": "focus_95", "name": "超级专注", "description": "单次学习专注度达到95%", "category": "专注", "icon": "🌟", "points": 80, "target": 95},
        
        # 里程碑成就
        {"id": "milestone_10", "name": "十次学习", "description": "完成10个学习会话", "category": "里程碑", "icon": "🎯", "points": 20, "target": 10},
        {"id": "milestone_50", "name": "五十次学习", "description": "完成50个学习会话", "category": "里程碑", "icon": "🎪", "points": 100, "target": 50},
        {"id": "milestone_100", "name": "百次学习", "description": "完成100个学习会话", "category": "里程碑", "icon": "🎊", "points": 250, "target": 100},
    ]
    
    # 计算每个成就的进度
    result = []
    for achievement in achievements:
        unlocked = False
        progress = 0.0
        
        if achievement['category'] == '时长':
            # 计算累计学习时长
            total_duration_query = db.query(
                func.sum(StudySession.duration).label('total')
            ).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).first()
            
            total_duration = total_duration_query[0] if total_duration_query and total_duration_query[0] else 0
            progress = min(total_duration / achievement['target'], 1.0)
            unlocked = total_duration >= achievement['target']
        
        elif achievement['category'] == '连续':
            # 计算连续学习天数
            study_dates = db.query(
                func.distinct(func.date(StudySession.start_time)).label('date')
            ).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).order_by(desc('date')).all()
            
            streak = 0
            today = datetime.utcnow().date()
            for i, (date_str,) in enumerate(study_dates):
                study_date = datetime.strptime(date_str, '%Y-%m-%d').date() if isinstance(date_str, str) else date_str
                expected_date = today - timedelta(days=i)
                if study_date == expected_date:
                    streak += 1
                else:
                    break
            
            progress = min(streak / achievement['target'], 1.0)
            unlocked = streak >= achievement['target']
        
        elif achievement['category'] == '专注':
            # 检查最高专注度
            max_focus_query = db.query(
                func.max(StudySession.focus_score).label('max_focus')
            ).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).first()
            
            max_focus = max_focus_query[0] if max_focus_query and max_focus_query[0] else 0
            progress = min(max_focus / achievement['target'], 1.0)
            unlocked = max_focus >= achievement['target']
        
        elif achievement['category'] == '里程碑':
            # 计算会话数量
            session_count = db.query(StudySession).filter(
                StudySession.user_id == child_id,
                StudySession.end_time != None
            ).count()
            
            progress = min(session_count / achievement['target'], 1.0)
            unlocked = session_count >= achievement['target']
        
        result.append({
            'id': achievement['id'],
            'name': achievement['name'],
            'description': achievement['description'],
            'category': achievement['category'],
            'icon': achievement['icon'],
            'points': achievement['points'],
            'unlocked': unlocked,
            'progress': round(progress * 100, 1)
        })
    
    # 计算总积分
    total_points = sum(a['points'] for a in result if a['unlocked'])
    
    return {
        "status": "success",
        "data": {
            "achievements": result,
            "total_points": total_points,
            "unlocked_count": sum(1 for a in result if a['unlocked']),
            "total_count": len(result)
        }
    }


@router.get("/children/{child_id}/ai-suggestions")
async def get_child_ai_suggestions(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的AI智能建议
    
    Args:
        child_id: 孩子ID
    
    Returns:
        AI智能建议列表
    """
    # 检查是否已绑定
    binding = db.query(ParentChild).filter(
        and_(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        )
    ).first()
    
    if not binding:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="未绑定该孩子"
        )
    
    suggestions = []
    
    # 1. 专注度建议
    avg_focus_query = db.query(
        func.avg(StudySession.focus_score).label('avg_focus')
    ).filter(
        StudySession.user_id == child_id,
        StudySession.start_time >= datetime.utcnow() - timedelta(days=7),
        StudySession.end_time != None
    ).first()
    
    if avg_focus_query and avg_focus_query[0]:
        avg_focus = avg_focus_query[0]
        if avg_focus < 70:
            suggestions.append({
                'id': 'focus_low',
                'title': '专注度偏低',
                'description': f'最近7天平均专注度为{avg_focus:.1f}%，建议调整学习环境，减少干扰源。',
                'priority': 'high',
                'category': 'focus',
                'action': '尝试关闭手机通知、选择安静的学习环境、使用番茄工作法'
            })
        elif avg_focus < 80:
            suggestions.append({
                'id': 'focus_medium',
                'title': '专注度有提升空间',
                'description': f'最近7天平均专注度为{avg_focus:.1f}%，可以进一步优化。',
                'priority': 'medium',
                'category': 'focus',
                'action': '保持当前学习状态，尝试延长单次学习时间'
            })
    
    # 2. 学习时长建议
    today_duration_query = db.query(
        func.sum(StudySession.duration).label('total')
    ).filter(
        StudySession.user_id == child_id,
        func.date(StudySession.start_time) == datetime.utcnow().date(),
        StudySession.end_time != None
    ).first()
    
    if today_duration_query and today_duration_query[0]:
        total_duration = today_duration_query[0]
        total_minutes = total_duration / 60
        
        if total_minutes > 120:
            suggestions.append({
                'id': 'duration_long',
                'title': '注意休息',
                'description': f'今日已学习{total_minutes:.0f}分钟，建议适当休息，避免过度疲劳。',
                'priority': 'high',
                'category': 'health',
                'action': '每学习45分钟休息10-15分钟，做眼保健操或简单运动'
            })
        elif total_minutes < 30:
            suggestions.append({
                'id': 'duration_short',
                'title': '增加学习时间',
                'description': f'今日仅学习{total_minutes:.0f}分钟，建议增加学习时长。',
                'priority': 'medium',
                'category': 'study',
                'action': '制定学习计划，每天至少学习1小时'
            })
    
    # 3. 异常行为建议
    behavior_query = db.query(
        BehaviorEvent.event_type,
        func.count(BehaviorEvent.id).label('count')
    ).join(
        StudySession, BehaviorEvent.session_id == StudySession.id
    ).filter(
        StudySession.user_id == child_id,
        BehaviorEvent.timestamp >= datetime.utcnow() - timedelta(days=7)
    ).group_by(BehaviorEvent.event_type).order_by(desc('count')).limit(3).all()
    
    for event_type, count in behavior_query:
        if count > 50:
            if event_type == 'leaving_seat':
                suggestions.append({
                    'id': 'behavior_leave_seat',
                    'title': '频繁离开座位',
                    'description': f'最近7天离开座位{count}次，建议减少离开频率。',
                    'priority': 'medium',
                    'category': 'behavior',
                    'action': '学习前准备好所需物品，减少不必要的走动'
                })
            elif event_type == 'looking_around':
                suggestions.append({
                    'id': 'behavior_look_around',
                    'title': '注意力分散',
                    'description': f'最近7天东张西望{count}次，建议提高专注度。',
                    'priority': 'medium',
                    'category': 'focus',
                    'action': '使用专注力训练方法，如番茄工作法'
                })
    
    # 4. 姿势建议
    posture_query = db.query(
        func.count(BehaviorEvent.id).label('count')
    ).join(
        StudySession, BehaviorEvent.session_id == StudySession.id
    ).filter(
        StudySession.user_id == child_id,
        BehaviorEvent.event_type == 'head_down',
        BehaviorEvent.timestamp >= datetime.utcnow() - timedelta(days=7)
    ).first()
    
    if posture_query and posture_query[0] and posture_query[0] > 30:
        count = posture_query[0]
        suggestions.append({
            'id': 'posture_head_down',
            'title': '注意坐姿',
            'description': f'最近7天低头{count}次，长期低头可能影响颈椎健康。',
            'priority': 'high',
            'category': 'health',
            'action': '调整座椅和显示器高度，保持正确坐姿，每30分钟活动颈部'
        })
    
    # 按优先级排序
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    suggestions.sort(key=lambda x: priority_order.get(x['priority'], 3))
    
    return {
        "status": "success",
        "data": suggestions
    }
