# 体育教学辅助网站 - 报名管理API路由 v2
# 运动会报名管理、资格验证、批量操作相关接口
# 完整的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import logging

from database import get_db
from schemas_sports_meet import (
    RegistrationCreate, RegistrationUpdate, RegistrationResponse, PaginatedRegistrationResponse,
    BatchRegistrationCreate, BatchRegistrationApproval, RegistrationStatusEnum,
    SuccessResponse
)
from crud_sports_meet import registration_crud, sports_meet_crud, event_crud
from .auth_wrapper import get_authenticated_user
from auth import require_permission, PermissionType
from models import User, Student, StudentClassRelation
from models_sports_meet import Registration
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

# V2报名管理系统健康检查
@router.get("/health/", response_model=Dict[str, Any])
async def health_check():
    """V2报名管理系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "module": "registration_management_v2",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "V2认证集成",
            "权限控制",
            "报名管理",
            "资格验证",
            "批量操作",
            "审核功能"
        ]
    }

# 报名管理端点
@router.get("/", response_model=PaginatedRegistrationResponse)
async def get_registrations(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=1000, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    student_id: Optional[int] = Query(None, description="学生ID"),
    status: Optional[str] = Query(None, description="报名状态"),
    grade: Optional[str] = Query(None, description="年级"),
    gender: Optional[str] = Query(None, description="性别"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db)
):
    """获取报名记录列表（暂时无需认证）"""
    try:
        logger.info(f"请求报名记录列表，页码: {page}, 页大小: {page_size}")
        
        # 计算分页参数
        skip = (page - 1) * page_size
        
        # 获取报名记录列表
        registrations, total = registration_crud.get_registrations(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            student_id=student_id,
            status=status,
            grade=grade,
            gender=gender,
            search=search,
            skip=skip,
            limit=page_size
        )
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size
        
        # 转换为响应模型
        registration_responses = [RegistrationResponse.model_validate(reg) for reg in registrations]
        
        logger.info(f"成功返回 {len(registration_responses)} 条报名记录，总计 {total} 条")
        
        return PaginatedRegistrationResponse(
            items=registration_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"获取报名记录列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取报名记录列表失败: {str(e)}"
        )

# --- 静态路由 (必须在 /{registration_id}/ 之前) ---

# 批量报名端点
@router.post("/batch/", response_model=Dict[str, Any])
async def batch_create_registrations(
    batch_data: BatchRegistrationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """批量创建报名记录"""
    try:
        registrations_data = batch_data.registrations
        
        if not registrations_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供报名数据"
            )
        
        logger.info(f"开始批量创建 {len(registrations_data)} 条报名记录")
        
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
        
        # 批量处理报名记录
        for i, reg_data in enumerate(registrations_data):
            try:
                # 获取学生ID
                student_id = reg_data.get('student_id') if isinstance(reg_data, dict) else getattr(reg_data, 'student_id', None)
                if not student_id:
                    errors.append({
                        "row": i + 1,
                        "error": "缺少student_id",
                        "data": str(reg_data)
                    })
                    failed_count += 1
                    continue
                
                # 验证学生是否存在
                student = db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    errors.append({
                        "row": i + 1,
                        "error": f"学生ID {student_id} 不存在",
                        "data": str(reg_data)
                    })
                    failed_count += 1
                    continue
                
                # 获取班级信息
                from models import StudentClassRelation, Class
                class_relation = db.query(StudentClassRelation).filter(
                    StudentClassRelation.student_id == student_id,
                    StudentClassRelation.is_current == True
                ).order_by(StudentClassRelation.id.desc()).first()
                
                class_name = ""
                grade = ""
                if class_relation:
                    class_obj = db.query(Class).filter(Class.id == class_relation.class_id).first()
                    if class_obj:
                        class_name = class_obj.class_name
                        grade = class_obj.grade
                
                # 验证报名规则 (新增)
                batch_errors = []
                from .registrations_local_utils import validate_registration_rules
                validate_registration_rules(db, sports_meet, event, student, batch_errors)
                if batch_errors:
                    errors.append({
                        "row": i + 1,
                        "error": '; '.join(batch_errors),
                        "data": str(reg_data)
                    })
                    failed_count += 1
                    continue
                
                # 创建报名数据
                registration_create = RegistrationCreate(
                    sports_meet_id=batch_data.sports_meet_id,
                    event_id=batch_data.event_id,
                    student_id=student_id,
                    student_name=student.real_name,
                    student_no=student.student_no,
                    gender=student.gender.value if student.gender else "male",
                    grade=grade,
                    class_name=class_name
                )
                
                # 创建报名记录
                # 刷新数据库，确保之前创建的记录可以被create_registration中的查询统计到
                db.flush()
                registration_crud.create_registration(db, registration_create)
                success_count += 1
                
                # 每处理50条记录提交一次
                if (i + 1) % 50 == 0:
                    db.commit()
                    logger.info(f"批量报名进度: {i + 1}/{len(registrations_data)}")
                
            except Exception as e:
                failed_count += 1
                errors.append({
                    "row": i + 1,
                    "error": str(e),
                    "data": str(reg_data)
                })
        
        # 最终提交
        db.commit()
        
        logger.info(f"批量报名完成，成功: {success_count}, 失败: {failed_count}")
        
        return {
            "message": "批量报名完成",
            "total": len(registrations_data),
            "success_count": success_count,
            "failed_count": failed_count,
            "success_rate": round(success_count / len(registrations_data) * 100, 1) if len(registrations_data) > 0 else 0,
            "errors": errors[:10],  # 只返回前10个错误
            "has_more_errors": len(errors) > 10,
            "created_by": current_user.username,
            "created_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量报名失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量报名失败: {str(e)}"
        )

# 批量审核端点
@router.put("/batch-approve/", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_APPROVE)
async def batch_approve_registrations(
    approval_data: BatchRegistrationApproval,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    批量审核报名记录 - V2增强版
    """
    try:
        registration_ids = approval_data.registration_ids
        approval_status = approval_data.status
        review_notes = approval_data.review_notes
        
        if not registration_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="未提供要审核的报名ID"
            )
        
        logger.info(f"用户 {current_user.username} 批量审核 {len(registration_ids)} 条报名记录")
        
        # 执行批量审核
        result = registration_crud.batch_approve_registrations(
            db=db,
            registration_ids=registration_ids,
            status=approval_status,
            reviewed_by=current_user.username,
            review_notes=review_notes
        )
        
        return {
            "message": f"批量审核完成，通过: {result['approved']}，拒绝: {result['rejected']}，失败: {result['failed']}",
            "approved": result["approved"],
            "rejected": result["rejected"],
            "failed": result["failed"],
            "approval_status": approval_status.value,
            "reviewed_by": current_user.username,
            "reviewed_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"批量审核失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量审核失败: {str(e)}"
        )

# 待审核报名端点
@router.get("/pending-approval/", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_APPROVE)
async def get_pending_approval_registrations(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=1000, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    grade: Optional[str] = Query(None, description="年级过滤"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取待审核的报名记录
    """
    try:
        logger.info(f"用户 {current_user.username} 请求待审核报名记录")
        
        # 获取待审核记录
        skip = (page - 1) * page_size
        registrations, total = registration_crud.get_registrations(
            db=db,
            sports_meet_id=sports_meet_id,
            event_id=event_id,
            status=RegistrationStatusEnum.pending.value,
            grade=grade,
            skip=skip,
            limit=page_size
        )
        
        # 转换为响应格式
        registration_responses = []
        for registration in registrations:
            reg_data = RegistrationResponse.model_validate(registration)
            # 添加额外信息
            days_pending = (datetime.now().date() - registration.registration_time.date()).days
            reg_data.days_pending = days_pending
            registration_responses.append(reg_data)
        
        total_pages = (total + page_size - 1) // page_size
        
        return {
            "items": registration_responses,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "summary": {
                "total_pending": total,
                "urgent_pending": len([r for r in registration_responses if r.days_pending > 7]),
                "recent_pending": len([r for r in registration_responses if r.days_pending <= 3])
            }
        }
        
    except Exception as e:
        logger.error(f"获取待审核记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取待审核记录失败: {str(e)}"
        )

# 学生报名历史端点
@router.get("/student/{student_id}/", response_model=Dict[str, Any])
async def get_student_registrations(
    student_id: int,
    sports_meet_id: Optional[int] = Query(None, description="运动会ID过滤"),
    status: Optional[str] = Query(None, description="状态过滤"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取学生的报名历史
    """
    try:
        logger.info(f"获取学生 {student_id} 的报名历史")
        
        # 验证学生是否存在
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"学生 {student_id} 不存在"
            )
        
        # 获取学生的报名记录
        registrations, total = registration_crud.get_registrations(
            db=db,
            student_id=student_id,
            sports_meet_id=sports_meet_id,
            status=status,
            skip=0,
            limit=100
        )
        
        # 按运动会分组
        registrations_by_meet = {}
        for registration in registrations:
            meet_id = registration.sports_meet_id
            if meet_id not in registrations_by_meet:
                # 获取运动会信息
                meet = sports_meet_crud.get_sports_meet(db, meet_id)
                registrations_by_meet[meet_id] = {
                    "sports_meet_name": meet.name if meet else f"运动会{meet_id}",
                    "sports_meet_status": meet.status.value if meet else "unknown",
                    "registrations": []
                }
            
            reg_data = RegistrationResponse.model_validate(registration)
            # 添加项目信息
            event = event_crud.get_event(db, registration.event_id)
            if event:
                reg_data.event_name = event.name
                reg_data.event_category = event.category
            
            registrations_by_meet[meet_id]["registrations"].append(reg_data)
        
        # 统计信息
        approved_count = len([r for r in registrations if r.status == RegistrationStatusEnum.approved])
        pending_count = len([r for r in registrations if r.status == RegistrationStatusEnum.pending])
        rejected_count = len([r for r in registrations if r.status == RegistrationStatusEnum.rejected])
        
        return {
            "student_id": student_id,
            "student_name": student.real_name,
            "total_registrations": total,
            "registrations_by_meet": registrations_by_meet,
            "statistics": {
                "approved": approved_count,
                "pending": pending_count,
                "rejected": rejected_count,
                "approval_rate": round(approved_count / total * 100, 1) if total > 0 else 0
            },
            "filters_applied": {
                "sports_meet_id": sports_meet_id,
                "status": status
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取学生报名历史失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取学生报名历史失败: {str(e)}"
        )

# 报名资格验证端点
@router.post("/validate-qualification/", response_model=Dict[str, Any])
async def validate_registration_qualification(
    validation_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    验证报名资格
    """
    try:
        student_id = validation_data.get("student_id")
        event_id = validation_data.get("event_id")
        sports_meet_id = validation_data.get("sports_meet_id")
        
        if not all([student_id, event_id, sports_meet_id]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少必要参数"
            )
        
        # 验证基础数据
        sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
        if not sports_meet:
            return {"qualified": False, "errors": ["运动会不存在"]}
        
        event = event_crud.get_event(db, event_id)
        if not event or event.sports_meet_id != sports_meet_id:
            return {"qualified": False, "errors": ["比赛项目不存在"]}
        
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            return {"qualified": False, "errors": ["学生不存在"]}
        
        # 资格验证逻辑
        qualification_errors = []
        
        # 调用统一验证逻辑
        from .registrations_local_utils import validate_registration_rules
        validate_registration_rules(db, sports_meet, event, student, qualification_errors)
        
        qualified = len(qualification_errors) == 0
        
        return {
            "qualified": qualified,
            "errors": qualification_errors,
            "student_name": student.real_name,
            "event_name": event.name,
            "sports_meet_name": sports_meet.name,
            "validation_time": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"验证报名资格失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"验证报名资格失败: {str(e)}"
        )

# 自动编排号码端点
@router.post("/auto-number/", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_UPDATE)
async def auto_assign_athlete_numbers(
    data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    自动为已通过审核的学生分配运动员号码
    """
    try:
        sports_meet_id = data.get("sports_meet_id")
        if not sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少 sports_meet_id"
            )
            
        logger.info(f"用户 {current_user.username} 请求自动分配运动员号码，运动会ID: {sports_meet_id}")
        
        result = registration_crud.auto_number_athletes(db, sports_meet_id)
        
        return {
            "success": True,
            "assigned_count": result.get('updated', 0),
            "total": result.get('total', 0),
            "message": f"自动编号完成，共处理 {result.get('total', 0)} 名学生，更新 {result.get('updated', 0)} 条记录"
        }
    except Exception as e:
        logger.error(f"自动化分配号码失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"自动化分配号码失败: {str(e)}"
        )

# --- 参数化路由 (必须在之后) ---

@router.post("/", response_model=RegistrationResponse, status_code=201)
async def create_registration(
    registration_data: RegistrationCreate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    创建单个报名记录 - V2增强版
    """
    try:
        logger.info(f"用户 {current_user.username} 创建报名记录，学生ID: {registration_data.student_id}, 项目ID: {registration_data.event_id}")
        
        # 验证资格 (通过CRUD内部逻辑)
        new_registration = registration_crud.create_registration(db, registration_data)
        
        logger.info(f"成功创建报名记录，ID: {new_registration.id}")
        
        return RegistrationResponse.model_validate(new_registration)
        
    except ValueError as e:
        logger.error(f"资格验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建报名记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建报名记录失败: {str(e)}"
        )

@router.get("/{registration_id}/", response_model=RegistrationResponse)
async def get_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取报名记录详情
    """
    try:
        registration = registration_crud.get_registration(db, registration_id)
        if not registration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="报名记录不存在"
            )
        
        return RegistrationResponse.model_validate(registration)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取报名记录详情失败: {str(e)}"
        )

@router.put("/{registration_id}/", response_model=RegistrationResponse)
async def update_registration(
    registration_id: int,
    registration_data: RegistrationUpdate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    更新报名记录
    """
    try:
        logger.info(f"用户 {current_user.username} 更新报名记录 {registration_id}")
        
        updated_registration = registration_crud.update_registration(
            db, registration_id, registration_data, current_user.username
        )
        if not updated_registration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="报名记录不存在"
            )
        
        logger.info(f"成功更新报名记录 {registration_id}")
        
        return RegistrationResponse.model_validate(updated_registration)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新报名记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新报名记录失败: {str(e)}"
        )

@router.delete("/{registration_id}/", response_model=SuccessResponse)
async def delete_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    删除报名记录
    """
    try:
        logger.info(f"用户 {current_user.username} 删除报名记录 {registration_id}")
        
        success = registration_crud.delete_registration(db, registration_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="报名记录不存在"
            )
        
        logger.info(f"成功删除报名记录 {registration_id}")
        
        return SuccessResponse(message="报名记录删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除报名记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除报名记录失败: {str(e)}"
        )

@router.get("/debug/info/")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2报名管理系统后端已实现",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET /health/",
            "GET /",
            "POST /batch/",
            "PUT /batch-approve/",
            "GET /pending-approval/",
            "GET /student/{student_id}/",
            "POST /validate-qualification/",
            "POST /auto-number/",
            "GET /{registration_id}/"
        ]
    }
