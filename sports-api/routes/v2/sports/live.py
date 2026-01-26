from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case
from typing import List, Dict, Any
from datetime import datetime, date

from database import get_db
from models_sports_meet import SportsMeet, Event, Schedule, Result, Registration, ScheduleStatusEnum
from crud_sports_meet import sports_meet_crud, event_crud

router = APIRouter()

@router.get("/overview", response_model=Dict[str, Any])
async def get_public_overview(
    sports_meet_id: int = Query(..., description="运动会ID"),
    db: Session = Depends(get_db)
):
    """公开赛事概览"""
    meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    if not meet:
        raise HTTPException(status_code=404, detail="运动会不存在")
        
    total_events = db.query(Event).filter(Event.sports_meet_id == sports_meet_id).count()
    finished_events_count = db.query(Event).filter(
        Event.sports_meet_id == sports_meet_id
    ).filter(
        ~db.query(Schedule).filter(
            Schedule.event_id == Event.id,
            Schedule.status != "completed"
        ).exists()
    ).count()
    
    records_broken = db.query(Result).filter(
        Result.sports_meet_id == sports_meet_id,
        Result.is_record == True
    ).count()
    
    return {
        "sports_meet_name": meet.name,
        "status": meet.status,
        "total_events": total_events,
        "finished_events": finished_events_count,
        "progress_percentage": round(finished_events_count / total_events * 100, 1) if total_events > 0 else 0,
        "records_broken": records_broken
    }

@router.get("/recent-results", response_model=List[Dict[str, Any]])
async def get_public_recent_results(
    sports_meet_id: int = Query(..., description="运动会ID"),
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """公开最新战报"""
    recent_results = db.query(Result).filter(
        Result.sports_meet_id == sports_meet_id,
        Result.is_final == True,
        Result.rank <= 3
    ).order_by(Result.updated_at.desc()).limit(limit * 3).all()
    
    # 聚合按项目分组
    event_results = {}
    for r in recent_results:
        if r.event_id not in event_results:
            event = event_crud.get_event(db, r.event_id)
            event_results[r.event_id] = {
                "event_name": event.name if event else "未知项目",
                "winners": []
            }
        
        event_results[r.event_id]["winners"].append({
            "rank": r.rank,
            "name": r.student_name,
            "class": r.registration.class_name if r.registration else "未知班级",
            "performance": r.performance,
            "is_record": r.is_record
        })
    
    return list(event_results.values())[:limit]

@router.get("/standings", response_model=List[Dict[str, Any]])
async def get_public_standings(
    sports_meet_id: int = Query(..., description="运动会ID"),
    db: Session = Depends(get_db)
):
    """公开积分榜"""
    query = db.query(
        Registration.class_name,
        func.sum(Result.points).label("total_points")
    ).join(Result, Result.registration_id == Registration.id).filter(
        Result.sports_meet_id == sports_meet_id,
        Result.points > 0
    ).group_by(Registration.class_name).order_by(desc("total_points")).limit(20)
    
    rows = query.all()
    results = []
    for i, row in enumerate(rows):
        results.append({
            "rank": i + 1,
            "class_name": row.class_name or "未知班级",
            "total_points": float(row.total_points or 0)
        })
    return results
