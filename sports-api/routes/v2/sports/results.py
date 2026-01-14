# 体育教学辅助网站 - 成绩管理API路由 v2
# 成绩录入、排名计算、验证统计相关接口
# 完整的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import logging

from database import get_db
from schemas_sports_meet import (
    ResultCreate, ResultUpdate, ResultResponse, PaginatedResultResponse,
    BatchResultCreate, SuccessResponse
)
from crud_sports_meet import result_crud, sports_meet_crud, event_crud, schedule_crud, registration_crud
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

# V2成绩管理系统健康检查
@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """V2成绩管理系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "module": "results_management_v2",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "V2认证集成",
            "权限控制",
            "成绩管理",
            "实时排名计算",
            "成绩验证",
            "统计功能"
        ]
    }

# 成绩管理端点
@router.get("/", response_model=PaginatedResultResponse)
async def get_results(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    schedule_id: Optional[int] = Query(None, description="赛程ID"),
    student_id: Optional[int] = Query(None, description="学生ID"),
    is_final: Optional[bool] = Query(None, description="是否最终成绩"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取成绩记录列表 - V2增强版
    
    支持按运动会、项目、赛程、学生等条件过滤
    集成V2认证和权限系统，支持分页查询
    """
    try:
        logger.info(f"用户 {current_user.username} 请求成绩记录列表，页码: {page}, 页大小: {page_size}")
        
        # 计算分页参数
        skip = (page - 1) * page_size
        
        # 获取成绩记录列表
        results, total = result_crud.get_results(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            schedule_id=schedule_id,
            student_id=student_id,
            is_final=is_final,
            skip=skip,
            limit=page_size
        )
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        # 转换为响应模型
        result_responses = [ResultResponse.model_validate(result) for result in results]
        
        logger.info(f"成功返回 {len(result_responses)} 条成绩记录，总计 {total} 条")
        
        return PaginatedResultResponse(
            items=result_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"获取成绩记录列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取成绩记录列表失败: {str(e)}"
        )
@router.post("/", response_model=ResultResponse, status_code=201)
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def create_result(
    result_data: ResultCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建成绩记录 - V2增强版
    
    录入比赛成绩，支持成绩验证
    集成V2权限控制和用户管理
    """
    try:
        logger.info(f"用户 {current_user.username} 创建成绩记录，学生ID: {result_data.student_id}, 项目ID: {result_data.event_id}")
        
        # 验证运动会是否存在
        sports_meet = sports_meet_crud.get_sports_meet(db, result_data.sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 验证比赛项目是否存在
        event = event_crud.get_event(db, result_data.event_id)
        if not event or event.sports_meet_id != result_data.sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 验证报名记录是否存在
        registration = registration_crud.get_registration(db, result_data.registration_id)
        if not registration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="报名记录不存在"
            )
        
        # 验证报名记录是否匹配
        if (registration.sports_meet_id != result_data.sports_meet_id or 
            registration.event_id != result_data.event_id or 
            registration.student_id != result_data.student_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="报名记录与成绩记录不匹配"
            )
        
        # 验证报名是否已通过审核
        if registration.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该学生报名未通过审核，无法录入成绩"
            )
        
        # 补充学生信息
        if not result_data.student_name:
            result_data.student_name = registration.student_name
        if not result_data.athlete_number:
            result_data.athlete_number = registration.athlete_number
        
        # 创建成绩记录
        new_result = result_crud.create_result(db, result_data, current_user.username)
        
        # 如果是最终成绩，重新计算排名
        if result_data.is_final:
            result_crud.calculate_rankings(db, result_data.event_id, result_data.schedule_id)
        
        logger.info(f"成功创建成绩记录，ID: {new_result.id}")
        
        return ResultResponse.model_validate(new_result)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建成绩记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建成绩记录失败: {str(e)}"
        )

@router.get("/{result_id}", response_model=ResultResponse)
async def get_result(
    result_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取成绩记录详情
    
    集成V2认证系统
    """
    try:
        result = result_crud.get_result(db, result_id)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="成绩记录不存在"
            )
        
        return ResultResponse.model_validate(result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取成绩记录详情失败: {str(e)}"
        )

@router.put("/{result_id}", response_model=ResultResponse)
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def update_result(
    result_id: int,
    result_data: ResultUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新成绩记录
    
    集成V2权限控制，支持成绩验证
    """
    try:
        logger.info(f"用户 {current_user.username} 更新成绩记录 {result_id}")
        
        # 获取现有成绩记录
        existing_result = result_crud.get_result(db, result_id)
        if not existing_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="成绩记录不存在"
            )
        
        # 更新成绩记录
        updated_result = result_crud.update_result(
            db, result_id, result_data, current_user.username
        )
        
        # 如果更新了最终成绩，重新计算排名
        if result_data.is_final is not False and updated_result.is_final:
            result_crud.calculate_rankings(db, updated_result.event_id, updated_result.schedule_id)
        
        logger.info(f"成功更新成绩记录 {result_id}")
        
        return ResultResponse.model_validate(updated_result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新成绩记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新成绩记录失败: {str(e)}"
        )

@router.delete("/{result_id}", response_model=SuccessResponse)
@require_permission(PermissionType.SPORTS_MEET_DELETE)
async def delete_result(
    result_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除成绩记录
    
    集成V2权限控制
    """
    try:
        logger.info(f"用户 {current_user.username} 删除成绩记录 {result_id}")
        
        # 获取成绩记录信息用于重新计算排名
        existing_result = result_crud.get_result(db, result_id)
        
        success = result_crud.delete_result(db, result_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="成绩记录不存在"
            )
        
        # 重新计算排名
        if existing_result and existing_result.is_final:
            result_crud.calculate_rankings(db, existing_result.event_id, existing_result.schedule_id)
        
        logger.info(f"成功删除成绩记录 {result_id}")
        
        return SuccessResponse(message="成绩记录删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除成绩记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除成绩记录失败: {str(e)}"
        )

# 批量录入成绩端点
@router.post("/batch", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def batch_create_results(
    batch_data: BatchResultCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量录入成绩 - V2增强版
    
    支持批量录入比赛成绩，集成成绩验证
    集成V2权限控制和异步处理
    """
    try:
        results_data = batch_data.results
        
        if not results_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供成绩数据"
            )
        
        logger.info(f"用户 {current_user.username} 开始批量录入 {len(results_data)} 条成绩记录")
        
        success_count = 0
        failed_count = 0
        errors = []
        
        # 验证运动会和项目是否存在
        sports_meet = sports_meet_crud.get_sports_meet(db, batch_data.sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        event = event_crud.get_event(db, batch_data.event_id)
        if not event or event.sports_meet_id != batch_data.sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 批量处理成绩记录
        for i, result_data in enumerate(results_data):
            try:
                # 创建成绩数据对象
                result_create = ResultCreate(
                    sports_meet_id=batch_data.sports_meet_id,
                    event_id=batch_data.event_id,
                    schedule_id=batch_data.schedule_id,
                    **result_data
                )
                
                # 验证报名记录是否存在
                registration = registration_crud.get_registration(db, result_create.registration_id)
                if not registration:
                    errors.append({
                        "row": i + 1,
                        "error": f"报名记录 {result_create.registration_id} 不存在",
                        "data": result_data
                    })
                    failed_count += 1
                    continue
                
                # 补充学生信息
                if not result_create.student_name:
                    result_create.student_name = registration.student_name
                if not result_create.athlete_number:
                    result_create.athlete_number = registration.athlete_number
                
                # 创建成绩记录
                result_crud.create_result(db, result_create, current_user.username)
                success_count += 1
                
                # 每处理50条记录提交一次
                if (i + 1) % 50 == 0:
                    db.commit()
                    logger.info(f"批量录入进度: {i + 1}/{len(results_data)}")
                
            except Exception as e:
                failed_count += 1
                errors.append({
                    "row": i + 1,
                    "error": str(e),
                    "data": result_data
                })
        
        # 最终提交
        db.commit()
        
        # 重新计算排名
        if success_count > 0:
            result_crud.calculate_rankings(db, batch_data.event_id, batch_data.schedule_id)
        
        logger.info(f"批量录入完成，成功: {success_count}, 失败: {failed_count}")
        
        return {
            "message": "批量录入完成",
            "total": len(results_data),
            "success": success_count,
            "failed": failed_count,
            "success_rate": round(success_count / len(results_data) * 100, 1) if len(results_data) > 0 else 0,
            "errors": errors[:10],  # 只返回前10个错误
            "has_more_errors": len(errors) > 10,
            "recorded_by": current_user.username,
            "recorded_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量录入成绩失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量录入成绩失败: {str(e)}"
        )

# 排名计算端点
@router.post("/calculate-rankings", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def calculate_event_rankings(
    ranking_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    计算项目排名 - V2增强版
    
    实时排名计算，支持不同项目的排名规则
    集成V2权限控制
    """
    try:
        event_id = ranking_data.get("event_id")
        schedule_id = ranking_data.get("schedule_id")
        
        if not event_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少项目ID"
            )
        
        logger.info(f"用户 {current_user.username} 计算项目 {event_id} 排名")
        
        # 验证项目是否存在
        event = event_crud.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 计算排名
        result_crud.calculate_rankings(db, event_id, schedule_id)
        
        # 获取更新后的排名
        rankings = result_crud.get_event_rankings(db, event_id, limit=20)
        
        ranking_list = []
        for result in rankings:
            ranking_list.append({
                "rank": result.rank,
                "student_name": result.student_name,
                "athlete_number": result.athlete_number,
                "performance": result.performance,
                "performance_value": result.performance_value,
                "points": result.points,
                "is_record": result.is_record,
                "verified": result.verified
            })
        
        logger.info(f"成功计算项目 {event_id} 排名，共 {len(ranking_list)} 名参赛者")
        
        return {
            "message": "排名计算完成",
            "event_id": event_id,
            "event_name": event.name,
            "schedule_id": schedule_id,
            "total_participants": len(ranking_list),
            "rankings": ranking_list,
            "calculated_by": current_user.username,
            "calculated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"计算排名失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"计算排名失败: {str(e)}"
        )

# 项目排名查询端点
@router.get("/rankings/{event_id}", response_model=Dict[str, Any])
async def get_event_rankings(
    event_id: int,
    gender: Optional[str] = Query(None, description="性别过滤"),
    limit: int = Query(10, ge=1, le=100, description="排名数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取项目排名
    
    支持按性别过滤的排名查询
    """
    try:
        logger.info(f"用户 {current_user.username} 查询项目 {event_id} 排名")
        
        # 验证项目是否存在
        event = event_crud.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 获取排名
        rankings = result_crud.get_event_rankings(db, event_id, gender, limit)
        
        ranking_list = []
        for result in rankings:
            ranking_list.append({
                "rank": result.rank,
                "student_id": result.student_id,
                "student_name": result.student_name,
                "athlete_number": result.athlete_number,
                "performance": result.performance,
                "performance_value": result.performance_value,
                "performance_unit": result.performance_unit,
                "points": result.points,
                "is_record": result.is_record,
                "is_final": result.is_final,
                "verified": result.verified,
                "recorded_time": result.recorded_time.isoformat() if result.recorded_time else None
            })
        
        return {
            "event_id": event_id,
            "event_name": event.name,
            "event_category": event.category,
            "gender_filter": gender,
            "total_ranked": len(ranking_list),
            "rankings": ranking_list,
            "query_time": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取项目排名失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取项目排名失败: {str(e)}"
        )

# 成绩验证端点
@router.put("/{result_id}/verify", response_model=ResultResponse)
@require_permission(PermissionType.SPORTS_MEET_APPROVE)
async def verify_result(
    result_id: int,
    verification_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    验证成绩记录
    
    对成绩进行验证确认，集成V2权限控制
    """
    try:
        verified = verification_data.get("verified", True)
        notes = verification_data.get("notes", "")
        
        logger.info(f"用户 {current_user.username} 验证成绩记录 {result_id}")
        
        # 更新验证状态
        from schemas_sports_meet import ResultUpdate
        update_data = ResultUpdate(
            verified=verified,
            notes=notes
        )
        
        updated_result = result_crud.update_result(
            db, result_id, update_data, current_user.username
        )
        
        if not updated_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="成绩记录不存在"
            )
        
        logger.info(f"成功验证成绩记录 {result_id}")
        
        return ResultResponse.model_validate(updated_result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"验证成绩失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"验证成绩失败: {str(e)}"
        )

# 成绩统计端点
@router.get("/statistics/{event_id}", response_model=Dict[str, Any])
async def get_event_statistics(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取项目成绩统计
    
    包括参赛人数、平均成绩、最佳成绩等统计信息
    """
    try:
        logger.info(f"用户 {current_user.username} 查询项目 {event_id} 成绩统计")
        
        # 验证项目是否存在
        event = event_crud.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 获取所有成绩记录
        results, total_results = result_crud.get_results(
            db=db,
            event_id=event_id,
            is_final=True,
            limit=1000
        )
        
        if not results:
            return {
                "event_id": event_id,
                "event_name": event.name,
                "total_participants": 0,
                "statistics": {},
                "message": "暂无成绩数据"
            }
        
        # 计算统计数据
        valid_results = [r for r in results if r.performance_value is not None and not r.is_disqualified]
        
        if valid_results:
            performance_values = [r.performance_value for r in valid_results]
            
            # 判断项目类型（时间类项目最小值最好，距离/分数类项目最大值最好）
            is_time_event = any(keyword in event.name for keyword in ['跑', '米', '秒'])
            
            if is_time_event:
                best_performance = min(performance_values)
                worst_performance = max(performance_values)
            else:
                best_performance = max(performance_values)
                worst_performance = min(performance_values)
            
            average_performance = sum(performance_values) / len(performance_values)
            
            # 性别统计
            male_results = [r for r in valid_results if hasattr(r, 'student') and r.student and r.student.gender == 'male']
            female_results = [r for r in valid_results if hasattr(r, 'student') and r.student and r.student.gender == 'female']
            
            statistics = {
                "total_participants": len(valid_results),
                "male_participants": len(male_results),
                "female_participants": len(female_results),
                "average_performance": round(average_performance, 2),
                "best_performance": best_performance,
                "worst_performance": worst_performance,
                "performance_range": abs(best_performance - worst_performance),
                "completion_rate": round(len(valid_results) / total_results * 100, 1) if total_results > 0 else 0,
                "verified_count": len([r for r in valid_results if r.verified]),
                "record_count": len([r for r in valid_results if r.is_record]),
                "disqualified_count": len([r for r in results if r.is_disqualified])
            }
        else:
            statistics = {
                "total_participants": 0,
                "male_participants": 0,
                "female_participants": 0,
                "average_performance": 0,
                "best_performance": None,
                "worst_performance": None,
                "performance_range": 0,
                "completion_rate": 0,
                "verified_count": 0,
                "record_count": 0,
                "disqualified_count": len([r for r in results if r.is_disqualified])
            }
        
        return {
            "event_id": event_id,
            "event_name": event.name,
            "event_category": event.category,
            "event_type": event.event_type.value,
            "statistics": statistics,
            "generated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取成绩统计失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取成绩统计失败: {str(e)}"
        )

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2成绩管理系统后端已实现",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET /health",
            "GET /",
            "POST /",
            "GET /{result_id}",
            "PUT /{result_id}",
            "DELETE /{result_id}",
            "POST /batch",
            "POST /calculate-rankings",
            "GET /rankings/{event_id}",
            "PUT /{result_id}/verify",
            "GET /statistics/{event_id}"
        ]
    }