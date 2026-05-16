"""
物体检测API端点
用于接收和处理客户端上传的YOLO检测结果
"""

from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.detection import DetectionResult
from app.models.session import StudySession
from app.models.parent_child import ParentChild
from app.models.user import User
from app.core.security import decode_access_token
from app.utils.timezone import to_iso_local, local_to_utc
from ..v1.auth import get_current_active_user
from .websocket import connection_manager
from app.schemas.detection import (
    DetectionUpload,
    DetectionUploadBatch,
    DetectionResponse,
    CurrentDetectionResponse,
    DetectionHistoryItem,
    DetectionStatsResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload")
async def upload_detection(
    request: DetectionUpload,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    上传检测结果

    客户端定时调用此接口（每10秒）来上传YOLO检测结果。
    如果检测到手机，会实时推送给家长端。

    请求参数:
        session_id: 本地会话ID
        detected_objects: 检测到的物品列表
        phone_duration: 手机使用时长（秒）
        focus_score: 专注度评分
    """
    try:
        # 检查会话是否存在
        active_session = db.query(StudySession).filter(
            StudySession.user_id == current_user.id,
            StudySession.end_time == None
        ).order_by(desc(StudySession.start_time)).first()

        if not active_session:
            logger.warning(f"[检测] 用户 {current_user.id} 没有活跃会话")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="没有活跃会话"
            )

        # 确定是否检测到手机
        phone_detected = 1 if 'phone' in request.detected_objects else 0

        # 创建检测结果记录
        detection = DetectionResult(
            user_id=current_user.id,
            session_id=request.session_id,
            detected_objects=request.detected_objects,
            phone_duration=request.phone_duration,
            focus_score=request.focus_score,
            phone_detected=phone_detected
        )

        db.add(detection)
        db.commit()
        db.refresh(detection)

        logger.info(
            f"[检测] user={current_user.id} session={active_session.id} "
            f"objects={request.detected_objects} phone={phone_detected} "
            f"focus={request.focus_score}%"
        )

        # 如果检测到手机，实时推送给家长
        if phone_detected:
            await push_phone_alert_to_parents(current_user.id, request.detected_objects, request.phone_duration, db)

        return {
            "success": True,
            "data": {
                "id": detection.id,
                "timestamp": to_iso_local(detection.timestamp)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"[检测] 上传检测结果失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传检测结果失败: {str(e)}"
        )


@router.post("/upload/batch")
async def upload_detection_batch(
    request: DetectionUploadBatch,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    批量上传检测结果

    用于离线同步场景，批量上传本地缓存的检测数据。
    """
    try:
        created_count = 0
        failed_count = 0

        for detection_data in request.detections:
            try:
                phone_detected = 1 if 'phone' in detection_data.detected_objects else 0

                detection = DetectionResult(
                    user_id=current_user.id,
                    session_id=detection_data.session_id,
                    detected_objects=detection_data.detected_objects,
                    phone_duration=detection_data.phone_duration,
                    focus_score=detection_data.focus_score,
                    phone_detected=phone_detected
                )

                db.add(detection)
                created_count += 1

            except Exception as e:
                logger.error(f"[检测] 批量上传失败: {e}")
                failed_count += 1

        db.commit()

        logger.info(f"[检测] 批量上传完成: 成功={created_count}, 失败={failed_count}")

        return {
            "success": True,
            "created": created_count,
            "failed": failed_count
        }

    except Exception as e:
        db.rollback()
        logger.error(f"[检测] 批量上传异常: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量上传检测结果失败: {str(e)}"
        )


@router.get("/current/{child_id}", response_model=CurrentDetectionResponse)
async def get_current_detection(
    child_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子当前的检测状态

    家长端调用此接口获取孩子的实时检测状态。
    如果没有最近的检测记录，返回默认状态。
    """
    try:
        # 验证家长权限（只能查看自己绑定的孩子）
        binding = db.query(ParentChild).filter(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        ).first()

        if not binding:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="没有权限查看该孩子的检测状态"
            )

        # 获取最近10秒内的检测记录
        recent_time = datetime.utcnow() - timedelta(seconds=10)
        latest = db.query(DetectionResult).filter(
            DetectionResult.user_id == child_id,
            DetectionResult.timestamp >= recent_time
        ).order_by(desc(DetectionResult.timestamp)).first()

        if latest:
            return CurrentDetectionResponse(
                child_id=child_id,
                objects=latest.detected_objects or [],
                phone_detected=bool(latest.phone_detected),
                phone_duration=latest.phone_duration,
                focus_score=latest.focus_score,
                last_update=to_iso_local(latest.timestamp)
            )

        # 没有检测记录，返回默认状态
        return CurrentDetectionResponse(
            child_id=child_id,
            objects=[],
            phone_detected=False,
            phone_duration=0,
            focus_score=100.0,
            last_update=to_iso_local(datetime.utcnow())
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[检测] 获取当前检测状态失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取当前检测状态失败: {str(e)}"
        )


@router.get("/history/{child_id}", response_model=List[DetectionHistoryItem])
async def get_detection_history(
    child_id: int,
    date: Optional[str] = None,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的检测历史记录

    Args:
        child_id: 孩子用户ID
        date: 日期筛选 (YYYY-MM-DD格式)，可选
        limit: 返回数量限制
    """
    try:
        # 验证家长权限
        binding = db.query(ParentChild).filter(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        ).first()

        if not binding:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="没有权限查看该孩子的检测历史"
            )

        # 构建查询
        query = db.query(DetectionResult).filter(
            DetectionResult.user_id == child_id
        )

        # 日期筛选
        if date:
            try:
                filter_date = datetime.strptime(date, '%Y-%m-%d')
                next_day = filter_date + timedelta(days=1)
                query = query.filter(
                    DetectionResult.timestamp >= filter_date,
                    DetectionResult.timestamp < next_day
                )
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="日期格式错误，应为 YYYY-MM-DD"
                )

        # 获取记录
        records = query.order_by(desc(DetectionResult.timestamp)).limit(limit).all()

        return [
            DetectionHistoryItem(
                id=r.id,
                detected_objects=r.detected_objects or [],
                phone_detected=bool(r.phone_detected),
                phone_duration=r.phone_duration,
                focus_score=r.focus_score,
                timestamp=to_iso_local(r.timestamp)
            )
            for r in records
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[检测] 获取检测历史失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取检测历史失败: {str(e)}"
        )


@router.get("/stats/{child_id}", response_model=DetectionStatsResponse)
async def get_detection_stats(
    child_id: int,
    date: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取孩子的物品使用统计

    Args:
        child_id: 孩子用户ID
        date: 日期 (YYYY-MM-DD格式)
    """
    try:
        # 验证家长权限
        binding = db.query(ParentChild).filter(
            ParentChild.parent_id == current_user.id,
            ParentChild.child_id == child_id
        ).first()

        if not binding:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="没有权限查看该孩子的统计数据"
            )

        # 解析日期
        try:
            filter_date = datetime.strptime(date, '%Y-%m-%d')
            next_day = filter_date + timedelta(days=1)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="日期格式错误，应为 YYYY-MM-DD"
            )

        # 查询当天的检测记录
        records = db.query(DetectionResult).filter(
            DetectionResult.user_id == child_id,
            DetectionResult.timestamp >= filter_date,
            DetectionResult.timestamp < next_day
        ).all()

        # 统计
        total = len(records)
        object_counts = {}
        phone_total_duration = 0
        total_focus = 0
        alert_count = 0

        for r in records:
            # 统计物品出现次数
            for obj in (r.detected_objects or []):
                object_counts[obj] = object_counts.get(obj, 0) + 1

            # 累加手机时长
            if r.phone_detected:
                phone_total_duration += r.phone_duration
                alert_count += 1

            total_focus += r.focus_score

        avg_focus = total_focus / total if total > 0 else 100.0

        return DetectionStatsResponse(
            child_id=child_id,
            date=date,
            total_detections=total,
            object_counts=object_counts,
            phone_total_duration=phone_total_duration,
            average_focus_score=round(avg_focus, 1),
            alert_count=alert_count
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[检测] 获取统计数据失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计数据失败: {str(e)}"
        )


async def push_phone_alert_to_parents(
    child_id: int,
    detected_objects: List[str],
    phone_duration: int,
    db: Session
):
    """
    向所有绑定的家长推送手机使用告警

    Args:
        child_id: 孩子用户ID
        detected_objects: 检测到的物品列表
        phone_duration: 手机使用时长
        db: 数据库会话
    """
    try:
        # 获取孩子信息
        child = db.query(User).filter(User.id == child_id).first()
        if not child:
            return

        # 获取绑定的家长
        bindings = db.query(ParentChild).filter(
            ParentChild.child_id == child_id
        ).all()

        # 构建告警消息
        alert_message = {
            "type": "phone_alert",
            "data": {
                "child_id": child_id,
                "child_username": child.username,
                "child_nickname": child.nickname,
                "phone_duration": phone_duration,
                "detected_objects": detected_objects,
                "timestamp": to_iso_local(datetime.utcnow())
            }
        }

        # 推送给每个家长
        for binding in bindings:
            parent_id = binding.parent_id
            success = await connection_manager.send_to_parent(parent_id, alert_message)
            if success:
                logger.info(f"[告警] 已推送手机告警给家长 {parent_id}")
            else:
                logger.warning(f"[告警] 推送手机告警给家长 {parent_id} 失败")

    except Exception as e:
        logger.error(f"[告警] 推送手机告警失败: {e}")
