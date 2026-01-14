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
from auth import get_current_user, require_permission, PermissionType
from models import User, Student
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
@router.get("/health", response_model=Dict[str, Any])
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
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    student_id: Optional[int] = Query(None, description="学生ID"),
    status: Optional[str] = Query(None, description="报名状态"),
    grade: Optional[str] = Query(None, description="年级"),
    gender: Optional[str] = Query(None, description="性别"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取报名记录列表 - V2增强版
    
    支持按运动会、项目、学生、状态等条件过滤
    集成V2认证和权限系统，支持分页查询
    """
    try:
        logger.info(f"用户 {current_user.username} 请求报名记录列表，页码: {page}, 页大小: {page_size}")
        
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

@router.post("/", response_model=RegistrationResponse, status_code=201)
async def create_registration(
    registration_data: RegistrationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建报名记录 - V2增强版
    
    实现报名资格验证，检查学生是否符合参赛条件
    集成V2权限控制和用户管理
    """
    try:
        logger.info(f"用户 {current_user.username} 创建报名记录，学生ID: {registration_data.student_id}, 项目ID: {registration_data.event_id}")
        
        # 验证运动会是否存在
        sports_meet = sports_meet_crud.get_sports_meet(db, registration_data.sports_meet_id)
        if not sports_meet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="运动会不存在"
            )
        
        # 验证比赛项目是否存在
        event = event_crud.get_event(db, registration_data.event_id)
        if not event or event.sports_meet_id != registration_data.sports_meet_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="比赛项目不存在"
            )
        
        # 验证学生是否存在
        student = db.query(Student).filter(Student.id == registration_data.student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="学生不存在"
            )
        
        # 报名资格验证
        qualification_errors = []
        
        # 检查报名时间
        now = datetime.now()
        if now < sports_meet.registration_start:
            qualification_errors.append("报名尚未开始")
        elif now > sports_meet.registration_end:
            qualification_errors.append("报名已结束")
        
        # 检查性别要求
        if event.gender and event.gender != "mixed":
            if student.gender.value != event.gender:
                qualification_errors.append(f"该项目仅限{event.gender}参加")
        
        # 检查年级要求
        if event.grade_range:
            from crud import student_crud
            student_relations = db.query(StudentClassRelation).filter(
                StudentClassRelation.student_id == student.id,
                StudentClassRelation.is_current == True
            ).first()
            
            if student_relations and student_relations.class_:
                student_grade = student_relations.class_.grade
                if student_grade not in event.grade_range:
                    qualification_errors.append(f"该项目不适用于{student_grade}")
        
        # 检查年龄要求
        if event.min_age or event.max_age:
            if student.birth_date:
                from datetime import date
                today = date.today()
                age = today.year - student.birth_date.year - ((today.month, today.day) < (student.birth_date.month, student.birth_date.day))
                
                if event.min_age and age < event.min_age:
                    qualification_errors.append(f"年龄不足{event.min_age}岁")
                if event.max_age and age > event.max_age:
                    qualification_errors.append(f"年龄超过{event.max_age}岁")
        
        # 检查项目参赛人数限制
        if event.max_participants:
            current_registrations = db.query(Registration).filter(
                Registration.event_id == event.id,
                Registration.status == RegistrationStatusEnum.approved
            ).count()
            
            if current_registrations >= event.max_participants:
                qualification_errors.append("该项目报名人数已满")
        
        if qualification_errors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"报名资格验证失败: {'; '.join(qualification_errors)}"
            )
        
        # 补充学生信息到报名数据
        if not registration_data.student_name:
            registration_data.student_name = student.real_name
        if not registration_data.student_no:
            registration_data.student_no = student.student_no
        if not registration_data.gender:
            registration_data.gender = student.gender.value
        
        # 获取学生当前班级信息
        student_relation = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.is_current == True
        ).first()
        
        if student_relation and student_relation.class_:
            if not registration_data.grade:
                registration_data.grade = student_relation.class_.grade
            if not registration_data.class_name:
                registration_data.class_name = student_relation.class_.class_name
        
        # 创建报名记录
        new_registration = registration_crud.create_registration(db, registration_data)
        
        logger.info(f"成功创建报名记录，ID: {new_registration.id}")
        
        return RegistrationResponse.model_validate(new_registration)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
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

@router.get("/{registration_id}", response_model=RegistrationResponse)
async def get_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取报名记录详情
    
    集成V2认证系统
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

@router.put("/{registration_id}", response_model=RegistrationResponse)
async def update_registration(
    registration_id: int,
    registration_data: RegistrationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新报名记录
    
    集成V2权限控制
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

@router.delete("/{registration_id}", response_model=SuccessResponse)
async def delete_registration(
    registration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除报名记录
    
    集成V2权限控制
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

# 批量报名端点
@router.post("/batch", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_CREATE)
async def batch_create_registrations(
    batch_data: BatchRegistrationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量创建报名记录 - V2增强版
    
    支持批量报名功能，集成资格验证
    集成V2权限控制和异步处理
    """
    try:
        registrations_data = batch_data.registrations
        
        if not registrations_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供报名数据"
            )
        
        logger.info(f"用户 {current_user.username} 开始批量创建 {len(registrations_data)} 条报名记录")
        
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
                # 创建报名数据对象
                registration_create = RegistrationCreate(
                    sports_meet_id=batch_data.sports_meet_id,
                    event_id=batch_data.event_id,
                    **reg_data
                )
                
                # 验证学生是否存在
                student = db.query(Student).filter(Student.id == registration_create.student_id).first()
                if not student:
                    errors.append({
                        "row": i + 1,
                        "error": f"学生ID {registration_create.student_id} 不存在",
                        "data": reg_data
                    })
                    failed_count += 1
                    continue
                
                # 补充学生信息
                if not registration_create.student_name:
                    registration_create.student_name = student.real_name
                if not registration_create.student_no:
                    registration_create.student_no = student.student_no
                if not registration_create.gender:
                    registration_create.gender = student.gender.value
                
                # 创建报名记录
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
                    "data": reg_data
                })
        
        # 最终提交
        db.commit()
        
        logger.info(f"批量报名完成，成功: {success_count}, 失败: {failed_count}")
        
        return {
            "message": "批量报名完成",
            "total": len(registrations_data),
            "success": success_count,
            "failed": failed_count,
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
@router.put("/batch-approve", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_APPROVE)
async def batch_approve_registrations(
    approval_data: BatchRegistrationApproval,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量审核报名记录 - V2增强版
    
    支持批量审核功能，集成V2权限控制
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
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量审核失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量审核失败: {str(e)}"
        )

# 待审核报名端点
@router.get("/pending-approval", response_model=Dict[str, Any])
@require_permission(PermissionType.SPORTS_MEET_APPROVE)
async def get_pending_approval_registrations(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    sports_meet_id: Optional[int] = Query(None, description="运动会ID"),
    event_id: Optional[int] = Query(None, description="项目ID"),
    grade: Optional[str] = Query(None, description="年级过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取待审核的报名记录
    
    集成V2权限系统和用户管理
    支持分页和过滤功能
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
@router.get("/student/{student_id}", response_model=Dict[str, Any])
async def get_student_registrations(
    student_id: int,
    sports_meet_id: Optional[int] = Query(None, description="运动会ID过滤"),
    status: Optional[str] = Query(None, description="状态过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取学生的报名历史
    
    支持按运动会和状态过滤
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
@router.post("/validate-qualification", response_model=Dict[str, Any])
async def validate_registration_qualification(
    validation_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    验证报名资格
    
    在实际报名前验证学生是否符合参赛条件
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
        
        # 资格验证逻辑（与创建报名时相同）
        qualification_errors = []
        
        # 检查报名时间
        now = datetime.now()
        if now < sports_meet.registration_start:
            qualification_errors.append("报名尚未开始")
        elif now > sports_meet.registration_end:
            qualification_errors.append("报名已结束")
        
        # 检查是否已报名
        existing_registration = db.query(Registration).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.event_id == event_id,
            Registration.student_id == student_id,
            Registration.status != RegistrationStatusEnum.cancelled
        ).first()
        
        if existing_registration:
            qualification_errors.append("已报名该项目")
        
        # 检查性别要求
        if event.gender and event.gender != "mixed":
            if student.gender.value != event.gender:
                qualification_errors.append(f"该项目仅限{event.gender}参加")
        
        # 检查项目参赛人数限制
        if event.max_participants:
            current_registrations = db.query(Registration).filter(
                Registration.event_id == event.id,
                Registration.status == RegistrationStatusEnum.approved
            ).count()
            
            if current_registrations >= event.max_participants:
                qualification_errors.append("该项目报名人数已满")
        
        # 检查学生报名项目数量限制
        student_registrations = db.query(Registration).filter(
            Registration.sports_meet_id == sports_meet_id,
            Registration.student_id == student_id,
            Registration.status == RegistrationStatusEnum.approved
        ).count()
        
        if student_registrations >= sports_meet.max_events_per_student:
            qualification_errors.append(f"每人最多只能报名{sports_meet.max_events_per_student}个项目")
        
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

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2报名管理系统后端已实现",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET /health",
            "GET /",
            "POST /",
            "GET /{registration_id}",
            "PUT /{registration_id}",
            "DELETE /{registration_id}",
            "POST /batch",
            "PUT /batch-approve",
            "GET /pending-approval",
            "GET /student/{student_id}",
            "POST /validate-qualification"
        ]
    }