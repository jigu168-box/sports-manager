# 体育教学辅助网站 - 运动会管理API路由 v2
# 运动会管理、比赛项目管理相关接口
# 完整的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import logging

from database import get_db
from schemas_sports_meet import (
    SportsMeetCreate, SportsMeetUpdate, SportsMeetResponse, PaginatedSportsMeetResponse,
    EventCreate, EventUpdate, EventResponse, PaginatedEventResponse,
    SportsMeetStatistics, EventStatistics, SuccessResponse
)
from crud_sports_meet import sports_meet_crud, event_crud
from auth import get_current_user, require_permission, PermissionType
from models import User
from middleware.auth_integration import (
    get_current_authenticated_user,
    require_authenticated_user,
    require_specific_permission,
    require_teacher_or_admin
)
# 性能优化中间件导入
from middleware.pagination import PaginationService, PaginationParams
from middleware.cache import cached, CacheKeys, cache_manager
from middleware.async_processor import task_manager, async_task, batch_process

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# V2运动会系统健康检查
@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """V2运动会系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "module": "sports_meet_v2",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "V2认证集成",
            "权限控制",
            "运动会管理",
            "比赛项目管理",
            "状态管理",
            "参赛规则配置",
            "分页查询",
            "缓存机制",
            "异步处理"
        ]
    }

# 运动会管理端点
@router.get("/", response_model=PaginatedSportsMeetResponse)
async def get_sports_meets(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="运动会状态"),
    school_id: Optional[int] = Query(None, description="学校ID"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    start_date: Optional[date] = Query(None, description="开始日期过滤"),
    end_date: Optional[date] = Query(None, description="结束日期过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取运动会列表 - V2增强版
    
    支持按状态、学校、时间等条件过滤
    集成V2认证和权限系统，支持分页查询
    """
    try:
        logger.info(f"用户 {current_user.username} 请求运动会列表，页码: {page}, 页大小: {page_size}")
        
        # 计算分页参数
        skip = (page - 1) * page_size
        
        # 获取运动会列表
        meets, total = sports_meet_crud.get_sports_meets(
            db=db,
            skip=skip,
            limit=page_size,
            status=status,
            school_id=school_id,
            search=search,
            start_date=start_date,
            end_date=end_date
        )
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        # 转换为响应模型
        meet_responses = [SportsMeetResponse.model_validate(meet) for meet in meets]
        
        logger.info(f"成功返回 {len(meet_responses)} 个运动会，总计 {total} 个")
        
        return PaginatedSportsMeetResponse(
            items=meet_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"获取运动会列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取运动会列表失败: {str(e)}"
        )

@router.post("/", response_model=SportsMeetResponse, status_code=201)
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def create_sports_meet(
    meet_data: SportsMeetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建运动会 - V2增强版
    
    创建新的运动会，设置基本信息、时间安排和参赛规则
    集成V2权限控制和用户管理
    """
    try:
        logger.info(f"用户 {current_user.username} 创建运动会: {meet_data.name}")
        
        # 验证日期逻辑
        if meet_data.end_date < meet_data.start_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="结束日期不能早于开始日期"
            )
        
        if meet_data.registration_end <= meet_data.registration_start:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="报名结束时间必须晚于报名开始时间"
            )
        
        # 创建运动会
        new_meet = sports_meet_crud.create_sports_meet(
            db=db, 
            sports_meet=meet_data, 
            created_by=current_user.username
        )
        
        logger.info(f"成功创建运动会，ID: {new_meet.id}, 名称: {new_meet.name}")
        
        return SportsMeetResponse.model_validate(new_meet)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建运动会失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建运动会失败: {str(e)}"
        )

@router.get("/{meet_id}", response_model=SportsMeetResponse)
async def get_sports_meet(
    meet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取运动会详情
    
    集成V2认证系统
    """
    try:
        meet = sports_meet_crud.get_sports_meet(db, meet_id)
        if not meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        return SportsMeetResponse.model_validate(meet)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取运动会详情失败: {str(e)}"
        )

@router.put("/{meet_id}", response_model=SportsMeetResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_sports_meet(
    meet_id: int,
    meet_data: SportsMeetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新运动会信息
    
    实现运动会状态管理
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 更新运动会 {meet_id}")
        
        updated_meet = sports_meet_crud.update_sports_meet(db, meet_id, meet_data)
        if not updated_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        logger.info(f"成功更新运动会 {meet_id}")
        
        return SportsMeetResponse.model_validate(updated_meet)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新运动会失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新运动会失败: {str(e)}"
        )

@router.delete("/{meet_id}", response_model=SuccessResponse)
@require_permission(PermissionType.SPORTS_MEET_DELETE)
async def delete_sports_meet(
    meet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除运动会
    
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 删除运动会 {meet_id}")
        
        success = sports_meet_crud.delete_sports_meet(db, meet_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        logger.info(f"成功删除运动会 {meet_id}")
        
        return SuccessResponse(message="运动会删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除运动会失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除运动会失败: {str(e)}"
        )

# 比赛项目管理端点
@router.get("/{meet_id}/events", response_model=PaginatedEventResponse)
async def get_events(
    meet_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    category: Optional[str] = Query(None, description="项目分类"),
    event_type: Optional[str] = Query(None, description="项目类型"),
    gender: Optional[str] = Query(None, description="性别要求"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取运动会的比赛项目列表
    
    支持按分类、类型、性别等条件过滤
    集成V2认证和权限系统
    """
    try:
        logger.info(f"用户 {current_user.username} 请求运动会 {meet_id} 的比赛项目")
        
        # 验证运动会是否存在
        meet = sports_meet_crud.get_sports_meet(db, meet_id)
        if not meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 计算分页参数
        skip = (page - 1) * page_size
        
        # 获取比赛项目列表
        events, total = event_crud.get_events(
            db=db,
            sports_meet_id=meet_id,
            skip=skip,
            limit=page_size,
            category=category,
            event_type=event_type,
            gender=gender,
            is_active=is_active,
            search=search
        )
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        # 转换为响应模型
        event_responses = [EventResponse.model_validate(event) for event in events]
        
        logger.info(f"成功返回 {len(event_responses)} 个比赛项目，总计 {total} 个")
        
        return PaginatedEventResponse(
            items=event_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取比赛项目列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取比赛项目列表失败: {str(e)}"
        )

@router.post("/{meet_id}/events", response_model=EventResponse, status_code=201)
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def create_event(
    meet_id: int,
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建比赛项目
    
    为运动会添加新的比赛项目
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 为运动会 {meet_id} 创建比赛项目: {event_data.name}")
        
        # 验证运动会是否存在
        meet = sports_meet_crud.get_sports_meet(db, meet_id)
        if not meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 设置运动会ID
        event_data.sports_meet_id = meet_id
        
        # 创建比赛项目
        new_event = event_crud.create_event(db, event_data)
        
        logger.info(f"成功创建比赛项目，ID: {new_event.id}, 名称: {new_event.name}")
        
        return EventResponse.model_validate(new_event)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建比赛项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建比赛项目失败: {str(e)}"
        )

@router.get("/{meet_id}/events/{event_id}", response_model=EventResponse)
async def get_event(
    meet_id: int,
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取比赛项目详情
    
    集成V2认证系统
    """
    try:
        event = event_crud.get_event(db, event_id)
        if not event or event.sports_meet_id != meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        return EventResponse.model_validate(event)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取比赛项目详情失败: {str(e)}"
        )

@router.put("/{meet_id}/events/{event_id}", response_model=EventResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_event(
    meet_id: int,
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新比赛项目
    
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 更新比赛项目 {event_id}")
        
        # 验证项目是否属于指定运动会
        event = event_crud.get_event(db, event_id)
        if not event or event.sports_meet_id != meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        updated_event = event_crud.update_event(db, event_id, event_data)
        if not updated_event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        logger.info(f"成功更新比赛项目 {event_id}")
        
        return EventResponse.model_validate(updated_event)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新比赛项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新比赛项目失败: {str(e)}"
        )

@router.delete("/{meet_id}/events/{event_id}", response_model=SuccessResponse)
@require_permission(PermissionType.SPORTS_MEET_DELETE)
async def delete_event(
    meet_id: int,
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除比赛项目
    
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 删除比赛项目 {event_id}")
        
        # 验证项目是否属于指定运动会
        event = event_crud.get_event(db, event_id)
        if not event or event.sports_meet_id != meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        success = event_crud.delete_event(db, event_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        logger.info(f"成功删除比赛项目 {event_id}")
        
        return SuccessResponse(message="比赛项目删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除比赛项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除比赛项目失败: {str(e)}"
        )

# 运动会状态管理端点
@router.put("/{meet_id}/status", response_model=SportsMeetResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_sports_meet_status(
    meet_id: int,
    status_data: Dict[str, str],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新运动会状态
    
    实现运动会状态管理（筹备中/报名中/进行中/已结束）
    集成V2权限控制
    """
    try:
        new_status = status_data.get("status")
        if not new_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少状态参数"
            )
        
        logger.info(f"用户 {current_user.username} 更新运动会 {meet_id} 状态为: {new_status}")
        
        # 验证状态值
        from schemas_sports_meet import SportsMeetStatusEnum
        try:
            status_enum = SportsMeetStatusEnum(new_status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的状态值: {new_status}"
            )
        
        # 更新状态
        from schemas_sports_meet import SportsMeetUpdate
        update_data = SportsMeetUpdate(status=status_enum)
        
        updated_meet = sports_meet_crud.update_sports_meet(db, meet_id, update_data)
        if not updated_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        logger.info(f"成功更新运动会 {meet_id} 状态")
        
        return SportsMeetResponse.model_validate(updated_meet)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新运动会状态失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新运动会状态失败: {str(e)}"
        )

# 运动会统计端点
@router.get("/{meet_id}/statistics", response_model=Dict[str, Any])
async def get_sports_meet_statistics(
    meet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取运动会统计信息
    
    包括项目数量、报名人数、参与率等统计数据
    集成V2认证系统
    """
    try:
        logger.info(f"用户 {current_user.username} 请求运动会 {meet_id} 统计信息")
        
        # 验证运动会是否存在
        meet = sports_meet_crud.get_sports_meet(db, meet_id)
        if not meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 获取项目统计
        events, total_events = event_crud.get_events(
            db=db,
            sports_meet_id=meet_id,
            is_active=True,
            limit=1000
        )
        
        # 获取报名统计
        from crud_sports_meet import registration_crud
        registrations, total_registrations = registration_crud.get_registrations(
            db=db,
            sports_meet_id=meet_id,
            limit=10000
        )
        
        # 按状态统计报名
        approved_registrations = len([r for r in registrations if r.status == "approved"])
        pending_registrations = len([r for r in registrations if r.status == "pending"])
        
        # 按性别统计
        male_participants = len([r for r in registrations if r.gender == "male" and r.status == "approved"])
        female_participants = len([r for r in registrations if r.gender == "female" and r.status == "approved"])
        
        # 按项目分类统计
        category_stats = {}
        for event in events:
            category = event.category or "其他"
            if category not in category_stats:
                category_stats[category] = {"events": 0, "registrations": 0}
            category_stats[category]["events"] += 1
            
            # 统计该项目的报名数
            event_registrations = len([r for r in registrations if r.event_id == event.id and r.status == "approved"])
            category_stats[category]["registrations"] += event_registrations
        
        statistics = {
            "sports_meet_id": meet_id,
            "sports_meet_name": meet.name,
            "status": meet.status,
            "total_events": total_events,
            "active_events": len([e for e in events if e.is_active]),
            "total_registrations": total_registrations,
            "approved_registrations": approved_registrations,
            "pending_registrations": pending_registrations,
            "approval_rate": round(approved_registrations / total_registrations * 100, 1) if total_registrations > 0 else 0,
            "gender_distribution": {
                "male": male_participants,
                "female": female_participants
            },
            "category_statistics": category_stats,
            "registration_period": {
                "start": meet.registration_start.isoformat(),
                "end": meet.registration_end.isoformat(),
                "is_open": meet.registration_start <= datetime.now() <= meet.registration_end
            },
            "generated_at": datetime.now().isoformat()
        }
        
        logger.info(f"成功返回运动会 {meet_id} 统计信息")
        
        return statistics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取运动会统计失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取运动会统计失败: {str(e)}"
        )

# 参赛规则配置端点
@router.put("/{meet_id}/rules", response_model=SportsMeetResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_sports_meet_rules(
    meet_id: int,
    rules_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新运动会参赛规则
    
    添加参赛规则配置功能
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 更新运动会 {meet_id} 参赛规则")
        
        # 验证运动会是否存在
        meet = sports_meet_crud.get_sports_meet(db, meet_id)
        if not meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 更新规则配置
        from schemas_sports_meet import SportsMeetUpdate
        update_data = SportsMeetUpdate(
            rules=rules_data.get("rules"),
            max_events_per_student=rules_data.get("max_events_per_student"),
            allow_team_events=rules_data.get("allow_team_events")
        )
        
        updated_meet = sports_meet_crud.update_sports_meet(db, meet_id, update_data)
        
        logger.info(f"成功更新运动会 {meet_id} 参赛规则")
        
        return SportsMeetResponse.model_validate(updated_meet)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新参赛规则失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新参赛规则失败: {str(e)}"
        )

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2运动会管理系统后端已实现",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET /health",
            "GET /",
            "POST /",
            "GET /{meet_id}",
            "PUT /{meet_id}",
            "DELETE /{meet_id}",
            "GET /{meet_id}/events",
            "POST /{meet_id}/events",
            "GET /{meet_id}/events/{event_id}",
            "PUT /{meet_id}/events/{event_id}",
            "DELETE /{meet_id}/events/{event_id}",
            "PUT /{meet_id}/status",
            "GET /{meet_id}/statistics",
            "PUT /{meet_id}/rules"
        ]
    }