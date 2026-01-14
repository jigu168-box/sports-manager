# 体育教学辅助网站 - 赛程管理API路由 v2
# 赛程安排、自动分组、手动调整相关接口
# 完整的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
import logging

from database import get_db
from schemas_sports_meet import (
    ScheduleCreate, ScheduleUpdate, ScheduleResponse, PaginatedScheduleResponse,
    ScheduleStatusEnum, SuccessResponse
)
from crud_sports_meet import schedule_crud, sports_meet_crud, event_crud, registration_crud
from auth import get_current_user, require_permission, PermissionType
from models import User
from middleware.auth_integration import (
    get_current_authenticated_user,
    require_authenticated_user,
    require_specific_permission,
    require_teacher_or_admin
)

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# V2赛程管理系统健康检查
@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """V2赛程管理系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "module": "schedule_management_v2",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "V2认证集成",
            "权限控制",
            "赛程管理",
            "自动分组算法",
            "手动调整功能",
            "时间冲突检测"
        ]
    }

# 赛程管理端点
@router.get("/", response_model=PaginatedScheduleResponse)
async def get_schedules(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    scheduled_date: Optional[date] = Query(None, description="比赛日期"),
    status: Optional[str] = Query(None, description="赛程状态"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取赛程列表 - V2增强版
    
    支持按运动会、项目、日期、状态等条件过滤
    集成V2认证和权限系统，支持分页查询
    """
    try:
        logger.info(f"用户 {current_user.username} 请求赛程列表，页码: {page}, 页大小: {page_size}")
        
        # 计算分页参数
        skip = (page - 1) * page_size
        
        # 获取赛程列表
        schedules, total = schedule_crud.get_schedules(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            scheduled_date=scheduled_date,
            status=status,
            skip=skip,
            limit=page_size
        )
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        # 转换为响应模型
        schedule_responses = [ScheduleResponse.model_validate(schedule) for schedule in schedules]
        
        logger.info(f"成功返回 {len(schedule_responses)} 个赛程，总计 {total} 个")
        
        return PaginatedScheduleResponse(
            items=schedule_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"获取赛程列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取赛程列表失败: {str(e)}"
        )

@router.post("/", response_model=ScheduleResponse, status_code=201)
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def create_schedule(
    schedule_data: ScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建赛程安排 - V2增强版
    
    创建新的赛程安排，支持时间冲突检测
    集成V2权限控制和用户管理
    """
    try:
        logger.info(f"用户 {current_user.username} 创建赛程安排，项目ID: {schedule_data.event_id}")
        
        # 验证运动会是否存在
        sports_meet = sports_meet_crud.get_sports_meet(db, schedule_data.sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 验证比赛项目是否存在
        event = event_crud.get_event(db, schedule_data.event_id)
        if not event or event.sports_meet_id != schedule_data.sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 验证比赛时间是否在运动会期间
        if schedule_data.scheduled_date < sports_meet.start_date or schedule_data.scheduled_date > sports_meet.end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="比赛日期必须在运动会期间内"
            )
        
        # 检查时间冲突
        conflict_schedules, _ = schedule_crud.get_schedules(
            db=db,
            sports_meet_id=schedule_data.sports_meet_id,
            scheduled_date=schedule_data.scheduled_date,
            limit=1000
        )
        
        for existing_schedule in conflict_schedules:
            if existing_schedule.venue == schedule_data.venue:
                # 检查时间重叠
                existing_start = existing_schedule.scheduled_time
                existing_end = existing_start + timedelta(minutes=existing_schedule.estimated_duration or 30)
                
                new_start = schedule_data.scheduled_time
                new_end = new_start + timedelta(minutes=schedule_data.estimated_duration or 30)
                
                if (new_start < existing_end and new_end > existing_start):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"时间冲突：场地 {schedule_data.venue} 在 {existing_start.strftime('%H:%M')} 已有安排"
                    )
        
        # 验证参赛者
        if schedule_data.participants:
            for participant_id in schedule_data.participants:
                # 检查参赛者是否已报名该项目
                registration = db.query(Registration).filter(
                    Registration.sports_meet_id == schedule_data.sports_meet_id,
                    Registration.event_id == schedule_data.event_id,
                    Registration.student_id == participant_id,
                    Registration.status == "approved"
                ).first()
                
                if not registration:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"参赛者 {participant_id} 未报名该项目或未通过审核"
                    )
        
        # 创建赛程
        new_schedule = schedule_crud.create_schedule(db, schedule_data)
        
        logger.info(f"成功创建赛程，ID: {new_schedule.id}")
        
        return ScheduleResponse.model_validate(new_schedule)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建赛程失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建赛程失败: {str(e)}"
        )

@router.get("/{schedule_id}", response_model=ScheduleResponse)
async def get_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取赛程详情
    
    集成V2认证系统
    """
    try:
        schedule = schedule_crud.get_schedule(db, schedule_id)
        if not schedule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="赛程不存在"
            )
        
        return ScheduleResponse.model_validate(schedule)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取赛程详情失败: {str(e)}"
        )

@router.put("/{schedule_id}", response_model=ScheduleResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_schedule(
    schedule_id: int,
    schedule_data: ScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新赛程安排
    
    支持手动调整功能，集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 更新赛程 {schedule_id}")
        
        # 获取现有赛程
        existing_schedule = schedule_crud.get_schedule(db, schedule_id)
        if not existing_schedule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="赛程不存在"
            )
        
        # 如果更新时间或场地，检查冲突
        if schedule_data.scheduled_time or schedule_data.venue:
            new_time = schedule_data.scheduled_time or existing_schedule.scheduled_time
            new_venue = schedule_data.venue or existing_schedule.venue
            new_date = schedule_data.scheduled_date or existing_schedule.scheduled_date
            
            # 检查时间冲突（排除当前赛程）
            conflict_schedules, _ = schedule_crud.get_schedules(
                db=db,
                sports_meet_id=existing_schedule.sports_meet_id,
                scheduled_date=new_date,
                limit=1000
            )
            
            for conflict_schedule in conflict_schedules:
                if conflict_schedule.id == schedule_id:  # 跳过当前赛程
                    continue
                    
                if conflict_schedule.venue == new_venue:
                    # 检查时间重叠
                    conflict_start = conflict_schedule.scheduled_time
                    conflict_end = conflict_start + timedelta(minutes=conflict_schedule.estimated_duration or 30)
                    
                    new_start = new_time
                    new_end = new_start + timedelta(minutes=schedule_data.estimated_duration or existing_schedule.estimated_duration or 30)
                    
                    if (new_start < conflict_end and new_end > conflict_start):
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"时间冲突：场地 {new_venue} 在 {conflict_start.strftime('%H:%M')} 已有安排"
                        )
        
        # 更新赛程
        updated_schedule = schedule_crud.update_schedule(db, schedule_id, schedule_data)
        if not updated_schedule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="赛程不存在"
            )
        
        logger.info(f"成功更新赛程 {schedule_id}")
        
        return ScheduleResponse.model_validate(updated_schedule)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新赛程失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新赛程失败: {str(e)}"
        )

@router.delete("/{schedule_id}", response_model=SuccessResponse)
@require_permission(PermissionType.SPORTS_MEET_DELETE)
async def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除赛程安排
    
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 删除赛程 {schedule_id}")
        
        success = schedule_crud.delete_schedule(db, schedule_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="赛程不存在"
            )
        
        logger.info(f"成功删除赛程 {schedule_id}")
        
        return SuccessResponse(message="赛程删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除赛程失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除赛程失败: {str(e)}"
        )

# 自动分组算法端点
@router.post("/auto-generate", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def auto_generate_schedules(
    generation_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    自动生成赛程安排 - V2增强版
    
    实现自动分组算法，根据报名情况自动安排赛程
    集成V2权限控制和异步处理
    """
    try:
        sports_meet_id = generation_data.get("sports_meet_id")
        event_id = generation_data.get("event_id")
        schedule_date = datetime.fromisoformat(generation_data.get("schedule_date")).date()
        start_time = datetime.fromisoformat(generation_data.get("start_time"))
        participants_per_heat = generation_data.get("participants_per_heat", 8)
        venue = generation_data.get("venue", "主赛场")
        
        if not all([sports_meet_id, event_id, schedule_date, start_time]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少必要参数"
            )
        
        logger.info(f"用户 {current_user.username} 自动生成赛程，项目ID: {event_id}")
        
        # 验证运动会和项目
        sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        event = event_crud.get_event(db, event_id)
        if not event or event.sports_meet_id != sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 自动生成赛程
        generated_schedules = schedule_crud.auto_generate_schedules(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            schedule_date=schedule_date,
            start_time=start_time,
            participants_per_heat=participants_per_heat
        )
        
        # 设置场地信息
        for schedule in generated_schedules:
            if not schedule.venue:
                schedule.venue = venue
                db.commit()
        
        logger.info(f"成功生成 {len(generated_schedules)} 个赛程")
        
        return {
            "message": f"成功生成 {len(generated_schedules)} 个赛程",
            "generated_schedules": len(generated_schedules),
            "sports_meet_id": sports_meet_id,
            "event_id": event_id,
            "event_name": event.name,
            "schedule_date": schedule_date.isoformat(),
            "start_time": start_time.isoformat(),
            "participants_per_heat": participants_per_heat,
            "generated_by": current_user.username,
            "generated_at": datetime.now().isoformat(),
            "schedules": [
                {
                    "id": s.id,
                    "round_name": s.round_name,
                    "group_name": s.group_name,
                    "heat_number": s.heat_number,
                    "scheduled_time": s.scheduled_time.isoformat(),
                    "participant_count": s.participant_count,
                    "venue": s.venue
                }
                for s in generated_schedules
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"自动生成赛程失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"自动生成赛程失败: {str(e)}"
        )

# 赛程日历视图端点
@router.get("/calendar", response_model=Dict[str, Any])
async def get_schedule_calendar(
    sports_meet_id: int = Query(..., description="运动会ID"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取赛程日历视图
    
    按日期组织赛程信息，便于日历展示
    """
    try:
        logger.info(f"用户 {current_user.username} 请求运动会 {sports_meet_id} 的赛程日历")
        
        # 验证运动会是否存在
        sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 设置默认日期范围
        if not start_date:
            start_date = sports_meet.start_date
        if not end_date:
            end_date = sports_meet.end_date
        
        # 获取日期范围内的所有赛程
        all_schedules = []
        current_date = start_date
        
        while current_date <= end_date:
            daily_schedules, _ = schedule_crud.get_schedules(
                db=db,
                sports_meet_id=sports_meet_id,
                scheduled_date=current_date,
                limit=1000
            )
            all_schedules.extend(daily_schedules)
            current_date += timedelta(days=1)
        
        # 按日期分组
        calendar_data = {}
        for schedule in all_schedules:
            date_key = schedule.scheduled_date.isoformat()
            if date_key not in calendar_data:
                calendar_data[date_key] = {
                    "date": date_key,
                    "schedules": [],
                    "total_events": 0,
                    "venues": set()
                }
            
            # 获取项目信息
            event = event_crud.get_event(db, schedule.event_id)
            
            schedule_info = {
                "id": schedule.id,
                "event_name": event.name if event else f"项目{schedule.event_id}",
                "event_category": event.category if event else "",
                "round_name": schedule.round_name,
                "group_name": schedule.group_name,
                "heat_number": schedule.heat_number,
                "scheduled_time": schedule.scheduled_time.strftime("%H:%M"),
                "venue": schedule.venue,
                "participant_count": schedule.participant_count,
                "status": schedule.status.value,
                "estimated_duration": schedule.estimated_duration
            }
            
            calendar_data[date_key]["schedules"].append(schedule_info)
            calendar_data[date_key]["total_events"] += 1
            if schedule.venue:
                calendar_data[date_key]["venues"].add(schedule.venue)
        
        # 转换venues为列表
        for date_data in calendar_data.values():
            date_data["venues"] = list(date_data["venues"])
            # 按时间排序
            date_data["schedules"].sort(key=lambda x: x["scheduled_time"])
        
        return {
            "sports_meet_id": sports_meet_id,
            "sports_meet_name": sports_meet.name,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_days": (end_date - start_date).days + 1,
            "total_schedules": len(all_schedules),
            "calendar_data": calendar_data,
            "summary": {
                "days_with_events": len(calendar_data),
                "total_events": sum(day["total_events"] for day in calendar_data.values()),
                "all_venues": list(set(schedule.venue for schedule in all_schedules if schedule.venue))
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取赛程日历失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取赛程日历失败: {str(e)}"
        )

# 时间冲突检测端点
@router.post("/check-conflicts", response_model=Dict[str, Any])
async def check_schedule_conflicts(
    conflict_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    检查赛程时间冲突
    
    在创建或更新赛程前检查时间和场地冲突
    """
    try:
        sports_meet_id = conflict_data.get("sports_meet_id")
        scheduled_date = datetime.fromisoformat(conflict_data.get("scheduled_date")).date()
        scheduled_time = datetime.fromisoformat(conflict_data.get("scheduled_time"))
        venue = conflict_data.get("venue")
        duration = conflict_data.get("estimated_duration", 30)
        exclude_schedule_id = conflict_data.get("exclude_schedule_id")  # 更新时排除当前赛程
        
        if not all([sports_meet_id, scheduled_date, scheduled_time, venue]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少必要参数"
            )
        
        # 获取同日期的所有赛程
        existing_schedules, _ = schedule_crud.get_schedules(
            db=db,
            sports_meet_id=sports_meet_id,
            scheduled_date=scheduled_date,
            limit=1000
        )
        
        conflicts = []
        new_start = scheduled_time
        new_end = new_start + timedelta(minutes=duration)
        
        for existing_schedule in existing_schedules:
            # 排除指定的赛程（用于更新时）
            if exclude_schedule_id and existing_schedule.id == exclude_schedule_id:
                continue
            
            # 检查场地冲突
            if existing_schedule.venue == venue:
                existing_start = existing_schedule.scheduled_time
                existing_end = existing_start + timedelta(minutes=existing_schedule.estimated_duration or 30)
                
                # 检查时间重叠
                if (new_start < existing_end and new_end > existing_start):
                    # 获取项目信息
                    event = event_crud.get_event(db, existing_schedule.event_id)
                    
                    conflicts.append({
                        "schedule_id": existing_schedule.id,
                        "event_name": event.name if event else f"项目{existing_schedule.event_id}",
                        "round_name": existing_schedule.round_name,
                        "group_name": existing_schedule.group_name,
                        "scheduled_time": existing_schedule.scheduled_time.strftime("%H:%M"),
                        "duration": existing_schedule.estimated_duration,
                        "venue": existing_schedule.venue,
                        "conflict_type": "time_venue",
                        "overlap_start": max(new_start, existing_start).strftime("%H:%M"),
                        "overlap_end": min(new_end, existing_end).strftime("%H:%M")
                    })
        
        has_conflicts = len(conflicts) > 0
        
        return {
            "has_conflicts": has_conflicts,
            "conflicts": conflicts,
            "conflict_count": len(conflicts),
            "check_parameters": {
                "sports_meet_id": sports_meet_id,
                "scheduled_date": scheduled_date.isoformat(),
                "scheduled_time": scheduled_time.strftime("%H:%M"),
                "venue": venue,
                "duration": duration
            },
            "suggestions": [
                "选择其他时间段",
                "选择其他场地",
                "调整比赛时长"
            ] if has_conflicts else [],
            "checked_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"检查时间冲突失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"检查时间冲突失败: {str(e)}"
        )

# 批量调整赛程端点
@router.put("/batch-adjust", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def batch_adjust_schedules(
    adjustment_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量调整赛程
    
    支持批量修改赛程时间、场地等信息
    实现手动调整功能
    """
    try:
        schedule_adjustments = adjustment_data.get("adjustments", [])
        
        if not schedule_adjustments:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供调整数据"
            )
        
        logger.info(f"用户 {current_user.username} 批量调整 {len(schedule_adjustments)} 个赛程")
        
        success_count = 0
        failed_count = 0
        errors = []
        
        for adjustment in schedule_adjustments:
            try:
                schedule_id = adjustment.get("schedule_id")
                update_data = adjustment.get("data", {})
                
                if not schedule_id:
                    errors.append("缺少赛程ID")
                    failed_count += 1
                    continue
                
                # 创建更新对象
                schedule_update = ScheduleUpdate(**update_data)
                
                # 执行更新
                updated_schedule = schedule_crud.update_schedule(db, schedule_id, schedule_update)
                if updated_schedule:
                    success_count += 1
                else:
                    errors.append(f"赛程 {schedule_id} 不存在")
                    failed_count += 1
                
            except Exception as e:
                failed_count += 1
                errors.append(f"调整赛程失败: {str(e)}")
        
        return {
            "message": "批量调整完成",
            "success": success_count,
            "failed": failed_count,
            "errors": errors[:10],
            "adjusted_by": current_user.username,
            "adjusted_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量调整赛程失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量调整赛程失败: {str(e)}"
        )

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2赛程管理系统后端已实现",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET /health",
            "GET /",
            "POST /",
            "GET /{schedule_id}",
            "PUT /{schedule_id}",
            "DELETE /{schedule_id}",
            "POST /auto-generate",
            "GET /calendar",
            "POST /check-conflicts",
            "PUT /batch-adjust"
        ]
    }