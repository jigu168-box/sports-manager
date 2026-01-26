from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Any
import logging

from database import get_db
from schemas_sports_meet import BroadcastCreate, BroadcastUpdate, BroadcastResponse, SuccessResponse
from crud_broadcast import create_broadcast, get_broadcasts, update_broadcast, delete_broadcast
from .auth_wrapper import get_authenticated_user
from auth import has_permission, PermissionType

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/", response_model=BroadcastResponse)
async def create_new_broadcast(
    broadcast: BroadcastCreate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """创建新的赛事广播/公告"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，需要管理员或裁决长权限"
        )
    
    try:
        return create_broadcast(db, broadcast, current_user.username)
    except Exception as e:
        logger.error(f"创建广播失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建广播失败: {str(e)}"
        )

@router.get("/", response_model=List[BroadcastResponse])
async def list_broadcasts(
    sports_meet_id: int = Query(..., description="运动会ID"),
    active_only: bool = Query(True, description="仅显示激活中的公告"),
    db: Session = Depends(get_db)
):
    """获取指定运动会的广播公告列表"""
    try:
        return get_broadcasts(db, sports_meet_id, active_only)
    except Exception as e:
        logger.error(f"获取广播列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广播列表失败: {str(e)}"
        )

@router.put("/{broadcast_id}/", response_model=BroadcastResponse)
async def modify_broadcast(
    broadcast_id: int,
    broadcast_update: BroadcastUpdate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """更新广播内容或状态"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    db_broadcast = update_broadcast(db, broadcast_id, broadcast_update)
    if not db_broadcast:
        raise HTTPException(status_code=404, detail="公告不存在")
    return db_broadcast

@router.delete("/{broadcast_id}/", response_model=SuccessResponse)
async def remove_broadcast(
    broadcast_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """删除广播公告"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    success = delete_broadcast(db, broadcast_id)
    if not success:
        raise HTTPException(status_code=404, detail="公告不存在")
    return SuccessResponse(message="删除成功")
