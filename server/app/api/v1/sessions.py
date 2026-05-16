"""
学习会话API端点
"""

from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.session import StudySession
from app.models.event import BehaviorEvent
from app.models.user import User
from app.models.parent_child import ParentChild
from app.core.security import decode_access_token
from app.utils.timezone import to_iso_local, local_to_utc
from app.schemas.validation import SessionCreate as SessionCreateValidation  # 导入验证模型
from ..v1.auth import get_current_active_user
from .websocket import connection_manager
from app.api.dependencies import get_session_cache
from app.core.cache import SessionCache
from pydantic import BaseModel

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic模型
class SessionCreate(BaseModel):
    """创建会话请求"""
    local_session_id: str
    user_id: int
    start_time: str
    end_time: str
    duration: int
    focus_score: float


class SessionBatchRequest(BaseModel):
    """批量会话请求"""
    sessions: List[SessionCreate]


class EventCreate(BaseModel):
    """创建事件请求"""
    session_id: int
    event_type: str
    severity: str
    duration: int
    timestamp: str


class EventBatchRequest(BaseModel):
    """批量事件请求"""
    events: List[EventCreate]


class FocusRecordCreate(BaseModel):
    """创建专注度记录请求"""
    session_id: int
    focus_score: float
    timestamp: str


class FocusRecordBatchRequest(BaseModel):
    """批量专注度记录请求"""
    focus_records: List[FocusRecordCreate]


@router.post("/heartbeat")
async def update_session_heartbeat(
    request: dict = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    更新会话心跳、当前姿态和专注度数据

    客户端定时调用此接口（每15秒）来更新会话的last_activity_time、current_posture、
    realtime_focus、posture_stats和focus_trend，用于在线状态判断和实时数据显示。

    请求参数:
        current_posture: 当前姿态
        realtime_focus: 实时专注度 (1分钟)
        average_focus: 平均专注度 (5分钟)
        posture_stats: 姿态统计分布 (JSON)
        focus_trend: 专注度趋势数据 (JSON)
    """
    import time
    start_time = time.time()

    try:
        # 查找当前用户的活跃会话（按开始时间降序，与状态查询端点保持一致）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            # 不再自动创建，返回错误
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有活跃会话，请先调用 /sessions/start"
            )

        # 更新基本信息
        active_session.last_activity_time = datetime.utcnow()
        active_session.current_posture = request.get('current_posture', '未检测')

        # 更新专注度数据
        if 'realtime_focus' in request:
            active_session.realtime_focus = float(request['realtime_focus'])

        if 'average_focus' in request:
            active_session.focus_score = float(request['average_focus'])

        # 更新姿态统计
        if 'posture_stats' in request:
            active_session.set_posture_stats(request['posture_stats'])

        # 更新专注度趋势
        if 'focus_trend' in request:
            active_session.set_focus_trend(request['focus_trend'])

        db.commit()
        db.refresh(active_session)

        # 心跳时也推送实时状态给家长
        try:
            from .websocket import push_status_to_parents
            heartbeat_status = {
                "focus_score": active_session.realtime_focus,
                "current_posture": active_session.current_posture,
            }
            await push_status_to_parents(current_user.id, heartbeat_status, db)
        except Exception as e:
            logger.warning(f"[心跳] 推送状态给家长失败(非致命): {e}")

        duration = time.time() - start_time
        logger.info(
            f"[心跳] user={current_user.id} session={active_session.id} "
            f"posture={active_session.current_posture} "
            f"focus={active_session.realtime_focus}% "
            f"duration={duration:.3f}s"
        )

        return {
            "status": "success",
            "session_id": active_session.id,
            "last_activity_time": to_iso_local(active_session.last_activity_time),
            "current_posture": active_session.current_posture,
            "realtime_focus": active_session.realtime_focus,
            "average_focus": active_session.focus_score
        }

    except Exception as e:
        db.rollback()
        duration = time.time() - start_time
        logger.error(f"[心跳] user={current_user.id} 更新失败 duration={duration:.3f}s: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新会话心跳失败"
        )


@router.post("/start")
async def start_session(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    cache: SessionCache = Depends(get_session_cache)
):
    """
    开始新的学习会话
    
    Returns:
        创建的会话信息
    """
    try:
        # 检查是否有未结束的会话（按开始时间降序，返回最新的）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()
        
        if active_session:
            # 返回现有会话
            session_data = {
                "id": active_session.id,
                "user_id": active_session.user_id,
                "start_time": to_iso_local(active_session.start_time),
                "duration": int((datetime.utcnow() - active_session.start_time).total_seconds()),
                "focus_score": active_session.focus_score or 0,
                "status": "active"
            }
            # 更新缓存
            await cache.set_session(active_session.id, session_data)
            return session_data
        
        # 创建新会话
        session = StudySession(
            user_id=current_user.id,
            start_time=datetime.utcnow(),
            status='active',
            last_activity_time=datetime.utcnow()
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)

        logger.info(f"✓ 用户 {current_user.id} 开始学习会话 {session.id}")
        logger.info(f"  会话详情: start_time={session.start_time}, end_time={session.end_time}, status={session.status}")
        
        session_data = {
            "id": session.id,
            "user_id": session.user_id,
            "start_time": to_iso_local(session.start_time),
            "duration": 0,
            "focus_score": 0,
            "status": "active"
        }
        
        # 缓存新会话
        await cache.set_session(session.id, session_data)
        await cache.invalidate_user_sessions(current_user.id)  # 清除用户会话列表缓存
        
        # 推送在线状态给家长
        await notify_parents_status_change(current_user.id, "online", db)
        
        return session_data
    
    except Exception as e:
        db.rollback()
        logger.error(f"开始学习会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"开始学习会话失败: {str(e)}"
        )


@router.get("/current")
async def get_current_session(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    cache: SessionCache = Depends(get_session_cache)
):
    """
    获取当前进行中的学习会话
    
    Returns:
        当前会话信息，如果没有则返回 null
    """
    try:
        # 尝试从缓存获取
        cached_sessions = await cache.get_user_sessions(current_user.id)
        if cached_sessions:
            logger.info(f"[缓存命中] 用户 {current_user.id} 的会话列表")
            # 从缓存中找到活跃会话
            for session in cached_sessions:
                if session.get("status") == "active":
                    return session
            return None
        
        logger.info(f"[缓存未命中] 用户 {current_user.id} 的会话列表")
        
        # 查找未结束的会话（按开始时间降序，返回最新的）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            return None
        
        # 计算会话时长
        duration = int((datetime.utcnow() - active_session.start_time).total_seconds())
        
        session_data = {
            "id": active_session.id,
            "user_id": active_session.user_id,
            "start_time": to_iso_local(active_session.start_time),
            "duration": duration,
            "focus_score": active_session.focus_score or 0,
            "status": "active"
        }
        
        # 缓存会话数据
        await cache.set_user_sessions(current_user.id, [session_data])
        
        return session_data
    
    except Exception as e:
        logger.error(f"获取当前会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取当前会话失败: {str(e)}"
        )


@router.post("/end")
async def end_session(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    cache: SessionCache = Depends(get_session_cache)
):
    """
    结束当前学习会话
    
    Returns:
        结束的会话信息
    """
    try:
        # 查找未结束的会话（按开始时间降序，返回最新的）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有进行中的学习会话"
            )

        # 结束会话
        active_session.end_time = datetime.utcnow()
        active_session.duration = int((active_session.end_time - active_session.start_time).total_seconds())
        active_session.status = 'completed'
        
        db.commit()
        db.refresh(active_session)
        
        logger.info(f"用户 {current_user.id} 结束学习会话 {active_session.id}")
        
        # 使会话缓存失效
        await cache.invalidate_session(active_session.id)
        await cache.invalidate_user_sessions(current_user.id)
        
        # 关键修复：触发统计数据更新
        try:
            from app.services.statistics_service import update_daily_statistics
            from app.api.dependencies import get_statistics_cache
            update_daily_statistics(db, current_user.id, active_session)
            logger.info(f"✓ 统计数据已更新: 用户 {current_user.id}")
            # 使统计缓存失效
            stats_cache = get_statistics_cache()
            await stats_cache.invalidate_user_stats(current_user.id)
        except Exception as e:
            logger.error(f"✗ 更新统计数据失败: {e}")
        
        # 推送离线状态给家长
        try:
            from app.api.v1.websocket import push_status_to_parents
            await push_status_to_parents(current_user.id, {}, db)
            logger.info(f"✓ 已推送离线状态给家长")
        except Exception as e:
            logger.error(f"✗ 推送离线状态失败: {e}")
        
        # 关键修复：通知家长会话已结束（触发数据刷新）
        try:
            bindings = db.query(ParentChild).filter(
                ParentChild.child_id == current_user.id
            ).all()
            
            for binding in bindings:
                parent_id = binding.parent_id
                
                # 发送会话结束通知
                session_end_message = {
                    "type": "child_session_ended",
                    "data": {
                        "child_id": current_user.id,
                        "child_username": current_user.username,
                        "child_nickname": current_user.nickname,
                        "session_id": active_session.id,
                        "duration": active_session.duration,
                        "focus_score": active_session.focus_score or 0,
                        "timestamp": to_iso_local(datetime.utcnow())
                    }
                }
                
                success = await connection_manager.send_to_parent(parent_id, session_end_message)
                if success:
                    logger.info(f"✓ 已通知家长 {parent_id} 孩子会话结束")
                else:
                    logger.warning(f"✗ 通知家长 {parent_id} 失败（可能离线）")
        except Exception as e:
            logger.error(f"✗ 通知家长会话结束失败: {e}")
        
        return {
            "id": active_session.id,
            "user_id": active_session.user_id,
            "start_time": to_iso_local(active_session.start_time),
            "end_time": to_iso_local(active_session.end_time),
            "duration": active_session.duration,
            "focus_score": active_session.focus_score or 0,
            "status": "completed"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"结束学习会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"结束学习会话失败: {str(e)}"
        )


@router.get("/history")
async def get_session_history(
    limit: int = 10,
    offset: int = 0,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取历史学习会话
    
    Args:
        limit: 返回数量限制
        offset: 偏移量
        
    Returns:
        历史会话列表
    """
    try:
        # 查询已完成的会话
        sessions = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time != None
        ).order_by(StudySession.start_time.desc()).limit(limit).offset(offset).all()
        
        result = []
        for session in sessions:
            result.append({
                "id": session.id,
                "user_id": session.user_id,
                "start_time": to_iso_local(session.start_time),
                "end_time": to_iso_local(session.end_time) if session.end_time else None,
                "duration": session.duration or 0,
                "focus_score": session.focus_score or 0,
                "status": session.status
            })
        
        return result
    
    except Exception as e:
        logger.error(f"获取历史会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取历史会话失败: {str(e)}"
        )


@router.post("/events")
async def create_behavior_event(
    event_type: str = Body(...),
    severity: str = Body(...),
    duration: int = Body(...),
    timestamp: str = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    记录单个行为事件到活跃会话
    
    实时记录学生的异常行为事件到MySQL数据库。
    
    Args:
        event_type: 事件类型 (head_down, looking_around, leaving_seat等)
        severity: 严重程度 (info, warning, critical)
        duration: 持续时间(秒)
        timestamp: 事件时间戳(ISO格式)
        current_user: 当前用户
        db: 数据库会话
        
    Returns:
        创建的事件ID
    """
    try:
        # 查找当前用户的活跃会话（按开始时间降序，返回最新的）
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有活跃的学习会话"
            )
        
        # 创建行为事件记录（客户端发送的是北京时间，转换为UTC存储）
        raw_timestamp = datetime.fromisoformat(timestamp)
        event = BehaviorEvent(
            session_id=active_session.id,
            event_type=event_type,
            severity=severity,
            duration=duration,
            timestamp=local_to_utc(raw_timestamp)
        )
        
        db.add(event)
        db.commit()
        db.refresh(event)
        
        logger.info(f"用户 {current_user.id} 记录行为事件: {event_type} (严重程度: {severity})")
        
        return {
            "status": "success",
            "event_id": event.id,
            "session_id": active_session.id,
            "event_type": event_type,
            "severity": severity,
            "timestamp": timestamp
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"记录行为事件失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"记录行为事件失败: {str(e)}"
        )


@router.post("/batch")
async def create_sessions_batch(
    request: SessionBatchRequest,
    db: Session = Depends(get_db)
):
    """
    批量创建学习会话
    
    Args:
        request: 批量会话请求
        db: 数据库会话
        
    Returns:
        创建结果
    """
    try:
        created_sessions = []
        failed_sessions = []
        
        for session_data in request.sessions:
            try:
                # 检查是否已存在（按 local_session_id 去重）
                existing = db.query(StudySession).filter(
                    StudySession.local_session_id == session_data.local_session_id
                ).first()

                if existing:
                    logger.warning(f"会话已存在(local_id): {session_data.local_session_id}")
                    continue

                # 客户端发送的是北京时间，转换为UTC存储
                raw_start = datetime.fromisoformat(session_data.start_time)
                raw_end = datetime.fromisoformat(session_data.end_time)
                utc_start = local_to_utc(raw_start)
                utc_end = local_to_utc(raw_end)

                # 额外去重：检查是否已有相同用户、相近开始时间的会话
                # （/sessions/start 创建的会话没有 local_session_id，需要按时间匹配）
                time_tolerance = timedelta(seconds=5)
                duplicate = db.query(StudySession).filter(
                    StudySession.user_id == session_data.user_id,
                    StudySession.start_time >= utc_start - time_tolerance,
                    StudySession.start_time <= utc_start + time_tolerance,
                ).first()

                if duplicate:
                    # 如果已有会话没有 local_session_id，补上它
                    if not duplicate.local_session_id:
                        duplicate.local_session_id = session_data.local_session_id
                    logger.warning(f"会话已存在(时间匹配): server_id={duplicate.id}, local_id={session_data.local_session_id}")
                    continue

                session = StudySession(
                    local_session_id=session_data.local_session_id,
                    user_id=session_data.user_id,
                    start_time=utc_start,
                    end_time=utc_end,
                    duration=session_data.duration,
                    focus_score=session_data.focus_score,
                    status='completed'
                )
                
                db.add(session)
                db.flush()  # 获取ID但不提交
                
                created_sessions.append({
                    "local_session_id": session_data.local_session_id,
                    "server_session_id": session.id
                })
            
            except Exception as e:
                logger.error(f"创建会话失败: {e}")
                failed_sessions.append({
                    "local_session_id": session_data.local_session_id,
                    "error": str(e)
                })
        
        # 提交所有成功的会话
        db.commit()

        # 更新每日统计
        from app.services.statistics_service import update_daily_statistics
        affected_users = set()

        for session_info in created_sessions:
            session = db.query(StudySession).get(session_info["server_session_id"])
            if session:
                affected_users.add(session.user_id)

        for user_id in affected_users:
            try:
                # 获取该用户所有新创建的会话
                user_sessions = [
                    db.query(StudySession).get(s["server_session_id"])
                    for s in created_sessions
                    if db.query(StudySession).get(s["server_session_id"]).user_id == user_id
                ]

                # 为每个会话更新统计
                for session in user_sessions:
                    if session:
                        update_daily_statistics(db, user_id, session)

                logger.info(f"✓ 用户 {user_id} 统计数据已更新")
            except Exception as e:
                logger.error(f"✗ 更新用户 {user_id} 统计失败: {e}")

        logger.info(f"批量创建会话完成: 成功={len(created_sessions)}, 失败={len(failed_sessions)}")
        
        return {
            "status": "success",
            "created": len(created_sessions),
            "failed": len(failed_sessions),
            "sessions": created_sessions,
            "errors": failed_sessions
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"批量创建会话异常: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量创建会话失败: {str(e)}"
        )


@router.post("/events/batch")
async def create_events_batch(
    request: EventBatchRequest,
    db: Session = Depends(get_db)
):
    """
    批量创建行为事件
    
    Args:
        request: 批量事件请求
        db: 数据库会话
        
    Returns:
        创建结果
    """
    try:
        created_count = 0
        failed_count = 0
        
        for event_data in request.events:
            try:
                # 查找会话
                session = db.query(StudySession).filter(
                    StudySession.id == event_data.session_id
                ).first()
                
                if not session:
                    logger.warning(f"会话不存在: {event_data.session_id}")
                    failed_count += 1
                    continue
                
                # 创建事件（客户端发送的是北京时间，转换为UTC存储）
                raw_ts = datetime.fromisoformat(event_data.timestamp)
                event = BehaviorEvent(
                    session_id=event_data.session_id,
                    event_type=event_data.event_type,
                    severity=event_data.severity,
                    duration=event_data.duration,
                    timestamp=local_to_utc(raw_ts)
                )
                
                db.add(event)
                created_count += 1
            
            except Exception as e:
                logger.error(f"创建事件失败: {e}")
                failed_count += 1
        
        # 提交所有成功的事件
        db.commit()
        
        logger.info(f"批量创建事件完成: 成功={created_count}, 失败={failed_count}")
        
        return {
            "status": "success",
            "created": created_count,
            "failed": failed_count
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"批量创建事件异常: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量创建事件失败: {str(e)}"
        )


@router.post("/focus/batch")
async def create_focus_records_batch(
    request: FocusRecordBatchRequest,
    db: Session = Depends(get_db)
):
    """
    批量创建专注度记录
    
    Args:
        request: 批量专注度记录请求
        db: 数据库会话
        
    Returns:
        创建结果
    """
    try:
        created_count = 0
        failed_count = 0
        
        for record_data in request.focus_records:
            try:
                # 查找会话
                session = db.query(StudySession).filter(
                    StudySession.id == record_data.session_id
                ).first()
                
                if not session:
                    logger.warning(f"会话不存在: {record_data.session_id}")
                    failed_count += 1
                    continue
                
                # 更新会话的专注度（使用最新值）
                session.focus_score = record_data.focus_score
                
                created_count += 1
            
            except Exception as e:
                logger.error(f"创建专注度记录失败: {e}")
                failed_count += 1
        
        # 提交所有更新
        db.commit()
        
        logger.info(f"批量创建专注度记录完成: 成功={created_count}, 失败={failed_count}")
        
        return {
            "status": "success",
            "created": created_count,
            "failed": failed_count
        }
    
    except Exception as e:
        db.rollback()
        logger.error(f"批量创建专注度记录异常: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量创建专注度记录失败: {str(e)}"
        )


async def notify_parents_status_change(child_id: int, status: str, db: Session):
    """
    通知家长孩子的状态变更

    Args:
        child_id: 孩子用户ID
        status: 状态 ("online" 或 "offline")
        db: 数据库会话
    """
    try:
        logger.info(f"[notify_parents_status_change] 孩子 {child_id} 状态变更: {status}")

        # 直接调用push_status_to_parents推送完整状态
        from app.api.v1.websocket import push_status_to_parents
        await push_status_to_parents(child_id, {}, db)

        logger.info(f"✓ 已推送孩子 {child_id} 的状态给家长")

    except Exception as e:
        logger.error(f"推送状态变更失败: {e}")
        import traceback
        logger.error(traceback.format_exc())

