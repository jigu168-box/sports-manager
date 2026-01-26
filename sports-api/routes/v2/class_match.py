from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import date, datetime
import logging

from database import get_db
from models_class_match import ClassMatch, ClassMatchNotice
from schemas_class_match import (
    ClassMatchCreate, ClassMatchUpdate, ClassMatchInDB,
    ClassMatchNoticeCreate, ClassMatchNoticeUpdate, ClassMatchNoticeInDB
)
from .sports.auth_wrapper import get_authenticated_user
from auth import has_permission, PermissionType

router = APIRouter(prefix="/class-match", tags=["班级赛管理"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=ClassMatchInDB)
def create_match(
    match_in: ClassMatchCreate, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """创建比赛安排 - 需管理员或教师权限"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(status_code=403, detail="权限不足")
        
    db_match = ClassMatch(**match_in.model_dump())
    db.add(db_match)
    db.commit()
    db.refresh(db_match)
    return db_match

@router.get("/", response_model=List[ClassMatchInDB])
def get_matches(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """获取比赛列表 - 需登录"""
    return db.query(ClassMatch).order_by(ClassMatch.match_date.desc()).offset(skip).limit(limit).all()

@router.get("/calendar")
def get_match_calendar(
    start_date: date, 
    end_date: date, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """获取日历看板数据 - 需登录"""
    matches = db.query(ClassMatch).filter(
        ClassMatch.match_date >= start_date,
        ClassMatch.match_date <= end_date
    ).all()
    
    calendar_data = {}
    for m in matches:
        d_str = m.match_date.isoformat()
        if d_str not in calendar_data:
            calendar_data[d_str] = {"total_matches": 0, "matches": []}
        
        calendar_data[d_str]["matches"].append(ClassMatchInDB.model_validate(m))
        calendar_data[d_str]["total_matches"] += 1
    
    return calendar_data

@router.get("/{match_id}", response_model=ClassMatchInDB)
def get_match(
    match_id: int, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """获取比赛详情 - 需登录"""
    match = db.query(ClassMatch).filter(ClassMatch.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="比赛记录不存在")
    return match

@router.put("/{match_id}", response_model=ClassMatchInDB)
def update_match(
    match_id: int, 
    match_in: ClassMatchUpdate, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """更新比赛安排 - 需管理员或教师权限"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(status_code=403, detail="权限不足")
        
    db_match = db.query(ClassMatch).filter(ClassMatch.id == match_id).first()
    if not db_match:
        raise HTTPException(status_code=404, detail="比赛记录不存在")
    
    update_data = match_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_match, key, value)
    
    db.commit()
    db.refresh(db_match)
    return db_match

@router.delete("/{match_id}")
def delete_match(
    match_id: int, 
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """删除比赛安排 - 需管理员或教师权限"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(status_code=403, detail="权限不足")
        
    db_match = db.query(ClassMatch).filter(ClassMatch.id == match_id).first()
    if not db_match:
        raise HTTPException(status_code=404, detail="比赛记录不存在")
    
    db.delete(db_match)
    db.commit()
    return {"message": "删除成功"}

# --- 通知相关接口 ---

@router.post("/notices", response_model=ClassMatchNoticeInDB)
def create_notice(
    notice_in: ClassMatchNoticeCreate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """发布新通知 - 需管理员或教师权限"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_notice = ClassMatchNotice(**notice_in.model_dump(), created_by=current_user.username)
    db.add(db_notice)
    db.commit()
    db.refresh(db_notice)
    return db_notice

@router.get("/notices/active", response_model=List[ClassMatchNoticeInDB])
def get_active_notices(
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """获取当前活跃的通知列表"""
    now = datetime.now()
    return db.query(ClassMatchNotice).filter(
        ClassMatchNotice.is_active == 1,
        (ClassMatchNotice.expires_at == None) | (ClassMatchNotice.expires_at > now)
    ).order_by(ClassMatchNotice.priority.desc(), ClassMatchNotice.created_at.desc()).all()

@router.delete("/notices/{notice_id}")
def delete_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """删除通知 - 需管理员或教师权限"""
    if not has_permission(current_user, PermissionType.SPORTS_MEET_UPDATE):
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_notice = db.query(ClassMatchNotice).filter(ClassMatchNotice.id == notice_id).first()
    if not db_notice:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    db.delete(db_notice)
    db.commit()
    return {"message": "通知已删除"}
