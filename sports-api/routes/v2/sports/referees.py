from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from schemas_sports_meet import RefereeCreate, RefereeUpdate, RefereeResponse, SuccessResponse
from crud_sports_meet import referee_crud, sports_meet_crud
from .auth_wrapper import get_authenticated_user

router = APIRouter(prefix="/sports/meets/{meet_id}/referees", tags=["裁判员管理"])

@router.get("/", response_model=List[RefereeResponse])
def read_referees(
    meet_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取裁判员列表"""
    meet = sports_meet_crud.get_sports_meet(db, meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
    return referee_crud.get_referees(db, sports_meet_id=meet_id, skip=skip, limit=limit)

@router.post("/", response_model=RefereeResponse)
def create_referee(
    meet_id: int,
    referee: RefereeCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_authenticated_user)
):
    """创建裁判员"""
    if referee.sports_meet_id != meet_id:
        raise HTTPException(status_code=400, detail="运动会ID不匹配")
    return referee_crud.create_referee(db, referee=referee)

@router.put("/{referee_id}", response_model=RefereeResponse)
def update_referee(
    meet_id: int,
    referee_id: int,
    referee: RefereeUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_authenticated_user)
):
    """更新裁判员信息"""
    db_referee = referee_crud.get_referee(db, referee_id)
    if not db_referee or db_referee.sports_meet_id != meet_id:
        raise HTTPException(status_code=404, detail="裁判员不存在")
    return referee_crud.update_referee(db, referee_id=referee_id, referee_update=referee)

@router.delete("/{referee_id}", response_model=SuccessResponse)
def delete_referee(
    meet_id: int,
    referee_id: int,
    db: Session = Depends(get_db)
):
    """删除裁判员"""
    db_referee = referee_crud.get_referee(db, referee_id)
    if not db_referee or db_referee.sports_meet_id != meet_id:
        raise HTTPException(status_code=404, detail="裁判员不存在")
    
    if referee_crud.delete_referee(db, referee_id=referee_id):
        return SuccessResponse(message="裁判员已删除")
    raise HTTPException(status_code=500, detail="删除失败")

@router.post("/batch-import", response_model=SuccessResponse)
def batch_import_refereees(
    meet_id: int,
    referees: List[RefereeCreate],
    db: Session = Depends(get_db)
):
    """批量导入裁判员"""
    imported_count = 0
    for referee in referees:
        if referee.sports_meet_id == meet_id:
            referee_crud.create_referee(db, referee)
            imported_count += 1
    
    return SuccessResponse(message=f"成功导入 {imported_count} 名裁判员")
