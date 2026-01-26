# 体育教学辅助网站 - 赛事指挥舱API路由
# 提供实时大屏所需的聚合数据接口
# 集成V2统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc, case
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
import logging

from database import get_db
from models_sports_meet import SportsMeet, Event, Schedule, Result, Registration, SportsMeetStatusEnum, ScheduleStatusEnum
from .auth_wrapper import get_authenticated_user
from models import User
from crud_sports_meet import sports_meet_crud, event_crud, schedule_crud

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# 1. 赛事总览数据
@router.get("/overview/", response_model=Dict[str, Any])
async def get_dashboard_overview(
    sports_meet_id: int = Query(..., description="运动会ID"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取赛事总览数据 (Big Numbers)
    - 参赛人数
    - 项目总数/已完赛数
    - 奖牌产生数
    """
    try:
        # 基本信息
        meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not meet:
            raise HTTPException(status_code=404, detail="运动会不存在")
            
        # 统计数据
        total_events = db.query(Event).filter(Event.sports_meet_id == sports_meet_id).count()
        # 参赛人数 (统计不重复的学生ID)
        total_participants = db.query(func.count(func.distinct(Registration.student_id))).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.status != "cancelled"
        ).scalar()
        
        # 完赛项目数 (逻辑更正：只要该项目下所有已发布的 Schedule 都已标记为 completed 状态，即认为项目完赛)
        finished_events_count = db.query(Event).filter(
            Event.sports_meet_id == sports_meet_id
        ).filter(
            ~db.query(Schedule).filter(
                Schedule.event_id == Event.id,
                Schedule.status != "completed"
            ).exists()
        ).count()
        
        # 特殊情况处理：如果该项目一个 Schedule 都没有，不应该算完赛
        real_event_with_schedule = db.query(func.count(func.distinct(Schedule.event_id))).filter(Schedule.sports_meet_id == sports_meet_id).scalar() or 0
        if finished_events_count > real_event_with_schedule:
             # 剔除掉没有 Schedule 的空项目
             finished_events_count = real_event_with_schedule
        
        # 金牌数 (Rank 1 的数量)
        gold_medals = db.query(Result).filter(
            Result.sports_meet_id == sports_meet_id,
            Result.rank == 1,
            Result.is_final == True
        ).count()
        
        # 破纪录数
        records_broken = db.query(Result).filter(
            Result.sports_meet_id == sports_meet_id,
            Result.is_record == True
        ).count()
        
        # 获取学校名称
        from models import School
        school_name = ""
        if meet.school_id:
            school = db.query(School).filter(School.id == meet.school_id).first()
            if school:
                school_name = school.school_name

        return {
            "school_name": school_name,
            "sports_meet_name": meet.name,
            "status": meet.status,
            "total_participants": total_participants,
            "total_events": total_events,
            "finished_events": finished_events_count,
            "progress_percentage": round(finished_events_count / total_events * 100, 1) if total_events > 0 else 0,
            "gold_medals": gold_medals,
            "records_broken": records_broken,
            "query_time": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"获取仪表盘概览失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 2. 当前正在进行的比赛
@router.get("/current-schedule/", response_model=Dict[str, Any])
async def get_current_schedule(
    sports_meet_id: int = Query(..., description="运动会ID"),
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取当前和即将开始的赛程
    - Ongoing: 正在进行
    - Upcoming: 即将开始
    """
    now = datetime.now()
    today = date.today()
    
    # 正在进行的 (Status = ongoing OR (Status = scheduled AND time within last 30 mins))
    # 逻辑增强：
    # 1. 优先展示状态明确为 "ongoing" 的赛程（不论日期）
    # 2. 展示今天的 "scheduled" 赛程
    schedule_query = db.query(Schedule, Event).join(Event).filter(
        Schedule.sports_meet_id == sports_meet_id,
        (
            (Schedule.status == "ongoing") | 
            ((Schedule.scheduled_date == today) & (Schedule.status == "scheduled"))
        )
    ).order_by(
        case(
            (Schedule.status == "ongoing", 0),
            else_=1
        ),
        Schedule.scheduled_time.asc()
    )
    
    all_schedules = schedule_query.all()
    
    ongoing = []
    upcoming = []
    
    for sch, evt in all_schedules:
        # 核心逻辑修正：直接根据数据库状态决定分类，不再进行二次系统时间窗口校验
        # 这样可以兼容跨天录入或补录数据的展示
        is_actually_ongoing = (sch.status == "ongoing" or sch.status == ScheduleStatusEnum.ongoing)
             
        item = {
            "schedule_id": sch.id,
            "event_name": evt.name,
            "round_name": sch.round_name,
            "group_name": sch.group_name,
            "time": sch.scheduled_time.strftime("%H:%M"),
            "venue": sch.venue,
            "status": "进行中" if is_actually_ongoing else "即将开始"
        }
        
        if is_actually_ongoing:
            ongoing.append(item)
        else:
            upcoming.append(item)
            
    # 限制返回数量
    return {
        "ongoing": ongoing,
        "upcoming": upcoming[:limit],
        "query_time": now.isoformat()
    }

# 3. 最新战报 (最近完赛成绩)
@router.get("/recent-results/", response_model=List[Dict[str, Any]])
async def get_recent_results(
    sports_meet_id: int = Query(..., description="运动会ID"),
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取最新出的成绩 (前三名)
    按更新时间倒序
    """
    # 找到最近有成绩更新的项目 (is_final=True)
    # 子查询：找到最近更新的 Result
    recent_events = db.query(Result.event_id, func.max(Result.updated_at).label("last_update")).filter(
        Result.sports_meet_id == sports_meet_id,
        Result.is_final == True
    ).group_by(Result.event_id).order_by(desc("last_update")).limit(limit).all()
    
    results_list = []
    
    for event_id, last_update in recent_events:
        event = event_crud.get_event(db, event_id)
        # 获取该项目前3名
        top3 = db.query(Result).filter(
            Result.event_id == event_id,
            Result.is_final == True,
            Result.rank <= 3
        ).order_by(Result.rank.asc()).all()
        
        if not top3:
            continue
            
        winners = []
        for r in top3:
            winners.append({
                "rank": r.rank,
                "name": r.student_name,
                "class": r.registration.class_name if r.registration else "",
                "performance": r.performance
            })
            
        results_list.append({
            "event_id": event.id,
            "event_name": event.name,
            "finished_at": last_update.strftime("%H:%M"),
            "winners": winners
        })
        
    return results_list

# 4. 积分榜
@router.get("/standings/", response_model=List[Dict[str, Any]])
async def get_standings(
    sports_meet_id: int = Query(..., description="运动会ID"),
    group_by: str = Query("class", description="分组方式: class (班级)"), # 后续可扩展 grade等
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取积分榜
    默认为班级积分榜
    """
    # 聚合查询
    # Join Result -> Registration to get class_name
    
    standings = []
    
    if group_by == "class":
        # Sum points by class and grade to ensure accurate counts for different grades with the same class name
        query = db.query(
            Registration.class_name,
            Registration.grade,
            func.sum(Result.points).label("total_points")
        ).join(Result, Result.registration_id == Registration.id).filter(
            Result.sports_meet_id == sports_meet_id,
            Result.points > 0
        ).group_by(Registration.class_name, Registration.grade).order_by(desc("total_points")).limit(limit)
        
        rows = query.all()
        
        from models import Class
        for i, row in enumerate(rows):
            # Lookup the exact class code using both name and grade context
            class_info = db.query(Class).filter(
                Class.class_name == row.class_name,
                Class.grade == row.grade
            ).first()
            
            standings.append({
                "rank": i + 1,
                "name": row.class_name or "未知班级",
                "grade": row.grade,
                "class_code": class_info.class_code if class_info else None,
                "total_points": float(row.total_points or 0),
                "medals": calculate_medals(db, sports_meet_id, row.class_name, row.grade)
            })
            
    return standings

def calculate_medals(db: Session, meet_id: int, class_name: str, grade: str = None):
    """辅助函数：计算某班级的金银铜牌数 (增加年级过滤以保证准确)"""
    if not class_name:
        return {"gold": 0, "silver": 0, "bronze": 0}
        
    query = db.query(
        Result.rank, func.count(Result.id)
    ).join(Registration).filter(
        Result.sports_meet_id == meet_id,
        Registration.class_name == class_name,
        Result.rank <= 3
    )
    
    if grade:
        query = query.filter(Registration.grade == grade)
        
    stats = query.group_by(Result.rank).all()
    
    medals = {"gold": 0, "silver": 0, "bronze": 0}
    for rank, count in stats:
        if rank == 1: medals["gold"] = count
        elif rank == 2: medals["silver"] = count
        elif rank == 3: medals["bronze"] = count
        
    return medals
