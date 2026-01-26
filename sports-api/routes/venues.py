from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any

from database import get_db
from schemas_sports_meet import VenueCreate, VenueUpdate, VenueResponse
from crud_sports_meet import venue_crud, sports_meet_crud
from .v2.sports.auth_wrapper import get_authenticated_user

router = APIRouter(
    prefix="/sports/meets/{meet_id}/venues",
    tags=["Sports Meet Venues"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[VenueResponse])
async def read_venues(
    meet_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """获取场馆列表"""
    # 验证运动会是否存在
    meet = sports_meet_crud.get_sports_meet(db, meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
        
    venues = venue_crud.get_venues(db, sports_meet_id=meet_id, skip=skip, limit=limit)
    return venues

@router.post("/", response_model=VenueResponse, status_code=status.HTTP_201_CREATED)
async def create_venue(
    meet_id: int,
    venue: VenueCreate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """创建场馆"""
    # 验证运动会是否存在
    meet = sports_meet_crud.get_sports_meet(db, meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
        
    return venue_crud.create_venue(db, venue=venue, sports_meet_id=meet_id)

@router.put("/{venue_id}/", response_model=VenueResponse)
async def update_venue(
    meet_id: int,
    venue_id: int,
    venue_update: VenueUpdate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """更新场馆"""
    # 验证运动会是否存在 (Optional but good for safety)
    meet = sports_meet_crud.get_sports_meet(db, meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")

    venue = venue_crud.get_venue(db, venue_id=venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
        
    # Verify venue belongs to meet
    if venue.sports_meet_id != meet_id:
         raise HTTPException(status_code=400, detail="该场馆不属于此运动会")
         
    updated_venue = venue_crud.update_venue(db, venue_id=venue_id, venue_update=venue_update)
    return updated_venue

@router.delete("/{venue_id}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_venue(
    meet_id: int,
    venue_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """删除场馆"""
    # 验证运动会是否存在
    meet = sports_meet_crud.get_sports_meet(db, meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")

    venue = venue_crud.get_venue(db, venue_id=venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
        
    if venue.sports_meet_id != meet_id:
         raise HTTPException(status_code=400, detail="该场馆不属于此运动会")
         
    success = venue_crud.delete_venue(db, venue_id=venue_id)
    if not success:
        raise HTTPException(status_code=500, detail="删除场馆失败")
