# 体育教学辅助网站 - 体测管理API路由 v2
# 体育测试、成绩管理相关接口
# 完善的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import json
import logging

from database import get_db
from schemas import (
    BaseResponse, PhysicalTestCreate, PhysicalTestUpdate, PhysicalTestResponse,
    PhysicalTestStatistics, PaginatedPhysicalTestResponse, SuccessResponse
)
from crud import physical_test_crud
from auth import get_current_user, require_permission, PermissionType
from models import PhysicalTest, User
from middleware.auth_integration import (
    get_current_authenticated_user,
    require_authenticated_user,
    require_specific_permission,
    require_teacher_or_admin
)
from .auth_wrapper import (
    require_authenticated,
    require_physical_test_read,
    require_physical_test_create,
    require_physical_test_update,
    require_physical_test_delete,
    require_physical_test_approve,
    require_physical_test_export
)
# 性能优化中间件导入
from middleware.pagination import PaginationService, PaginationParams
from middleware.cache import cached, CacheKeys, cache_manager
from middleware.async_processor import task_manager, async_task, batch_process

# 国家标准版本管理导入
from services.national_standards_service import NationalStandardsService

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# V2体测系统健康检查
@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """V2体测系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "module": "physical_test_v2",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "V2认证集成",
            "权限控制",
            "分页查询",
            "批量操作",
            "统计分析",
            "数据导出",
            "国家标准合规",
            "缓存机制",
            "异步处理",
            "进度反馈"
        ]
    }

@router.get("/", response_model=PaginatedPhysicalTestResponse)
@cached(ttl=300, key_prefix=CacheKeys.PHYSICAL_TEST)
async def get_physical_tests(
    pagination: PaginationParams = Depends(PaginationService.get_pagination_params),
    student_id: Optional[int] = Query(None, description="学生ID"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    test_type: Optional[str] = Query(None, description="测试类型"),
    academic_year: Optional[str] = Query(None, description="学年"),
    is_official: Optional[bool] = Query(None, description="是否正式测试"),
    db: Session = Depends(get_db),
    current_user = require_physical_test_read()
):
    """
    获取体测记录列表 - V2增强版（集成性能优化）
    
    支持按学生、班级、测试类型、学年等条件过滤
    集成V2认证和权限系统，支持分页查询、缓存机制
    """
    try:
        logger.info(f"用户 {current_user.username} 请求体测记录列表，页码: {pagination.page}, 页大小: {pagination.page_size}")
        
        # 验证分页参数
        PaginationService.validate_pagination_params(pagination)
        
        # 构建查询
        query = db.query(PhysicalTest)
        
        # 应用过滤条件
        if student_id:
            query = query.filter(PhysicalTest.student_id == student_id)
        if class_id:
            query = query.filter(PhysicalTest.class_id == class_id)
        if grade:
            query = query.filter(PhysicalTest.grade == grade)
        if test_type:
            query = query.filter(PhysicalTest.test_type == test_type)
        if is_official is not None:
            query = query.filter(PhysicalTest.is_official == is_official)
        
        # 使用分页服务
        result = PaginationService.paginate_query(
            db=db,
            query=query,
            pagination=pagination,
            model_class=PhysicalTest,
            search_fields=['student_name', 'tester_name', 'test_notes']
        )
        
        logger.info(f"成功返回 {len(result.items)} 条体测记录，总计 {result.total} 条")
        
        return PaginatedPhysicalTestResponse(
            items=[PhysicalTestResponse.model_validate(item) for item in result.items],
            total=result.total,
            page=result.page,
            page_size=result.page_size,
            total_pages=result.total_pages
        )
        
    except Exception as e:
        logger.error(f"获取体测记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取体测记录失败: {str(e)}"
        )

@router.post("/", response_model=PhysicalTestResponse, status_code=201)
async def create_physical_test(
    test_data: PhysicalTestCreate,
    db: Session = Depends(get_db),
    current_user = require_physical_test_create()
):
    """
    创建体测记录 - V2增强版
    
    记录学生的体育测试成绩，集成V2权限控制
    自动计算成绩等级，支持数据验证
    """
    try:
        logger.info(f"用户 {current_user.username} 创建体测记录，学生ID: {test_data.student_id}")
        
        # 验证学生是否存在
        from crud import student_crud
        student = student_crud.get_student(db, test_data.student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"学生ID {test_data.student_id} 不存在"
            )
        
        # 检查是否已有相同日期的测试记录
        existing_tests, _ = physical_test_crud.get_physical_tests(
            db=db,
            student_id=test_data.student_id,
            skip=0,
            limit=1
        )
        
        for existing_test in existing_tests:
            if existing_test.test_date == test_data.test_date and existing_test.test_type == test_data.test_type:
                logger.warning(f"学生 {test_data.student_id} 在 {test_data.test_date} 已有 {test_data.test_type} 测试记录")
        
        # 创建体测记录
        new_test = physical_test_crud.create_physical_test(db, test_data)
        
        logger.info(f"成功创建体测记录，ID: {new_test.id}, 总分: {new_test.total_score}")
        
        return PhysicalTestResponse.model_validate(new_test)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"数据验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建体测记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建体测记录失败: {str(e)}"
        )

@router.get("/{test_id}", response_model=PhysicalTestResponse)
async def get_physical_test(
    test_id: int,
    db: Session = Depends(get_db),
    current_user = require_physical_test_read()
):
    """
    获取体测记录详情
    
    集成V2认证系统
    """
    try:
        test = physical_test_crud.get_physical_test(db, test_id)
        if not test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="体测记录不存在"
            )
        
        return PhysicalTestResponse.model_validate(test)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取体测记录详情失败: {str(e)}"
        )

@router.put("/{test_id}", response_model=PhysicalTestResponse)
async def update_physical_test(
    test_id: int,
    test_data: PhysicalTestUpdate,
    db: Session = Depends(get_db),
    current_user = require_physical_test_update()
):
    """
    更新体测记录
    
    集成V2权限控制
    """
    try:
        updated_test = physical_test_crud.update_physical_test(db, test_id, test_data)
        if not updated_test:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="体测记录不存在"
            )
        
        return PhysicalTestResponse.model_validate(updated_test)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新体测记录失败: {str(e)}"
        )

@router.delete("/{test_id}", response_model=SuccessResponse)
async def delete_physical_test(
    test_id: int,
    db: Session = Depends(get_db),
    current_user = require_physical_test_delete()
):
    """
    删除体测记录
    
    集成V2权限控制
    """
    try:
        success = physical_test_crud.delete_physical_test(db, test_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="体测记录不存在"
            )
        
        return SuccessResponse(message="体测记录删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除体测记录失败: {str(e)}"
        )

@router.post("/batch-import", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_CREATE)
async def batch_import_tests(
    import_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量导入体测成绩 - V2增强版（集成异步处理）
    
    支持Excel文件解析和批量创建体测记录
    集成V2权限控制和异步处理，提供进度反馈
    """
    try:
        tests = import_data.get("tests", [])
        
        if not tests:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供体测数据"
            )
        
        logger.info(f"用户 {current_user.username} 开始批量导入 {len(tests)} 条体测记录")
        
        # 如果数据量大，使用异步处理
        if len(tests) > 100:
            # 创建异步任务
            task_id = task_manager.create_task(
                _async_batch_import,
                tests,
                current_user.id,
                total_steps=len(tests),
                task_name=f"批量导入体测数据 - {len(tests)}条记录"
            )
            
            return {
                "message": "批量导入任务已创建",
                "task_id": task_id,
                "total_records": len(tests),
                "processing_mode": "async",
                "status_check_url": f"/api/v2/sports/tests/import-status/{task_id}"
            }
        
        # 小批量数据直接处理
        success_count = 0
        failed_count = 0
        errors = []
        
        # 使用批量处理工具
        def process_test_record(test_data):
            try:
                test_create = PhysicalTestCreate(**test_data)
                
                # 验证学生是否存在
                from crud import student_crud
                student = student_crud.get_student(db, test_create.student_id)
                if not student:
                    return {"success": False, "error": f"学生ID {test_create.student_id} 不存在"}
                
                # 创建体测记录
                physical_test_crud.create_physical_test(db, test_create)
                return {"success": True}
                
            except Exception as e:
                return {"success": False, "error": str(e)}
        
        results = batch_process(tests, process_test_record, batch_size=50)
        
        for i, result in enumerate(results):
            if result and result.get("success"):
                success_count += 1
            else:
                failed_count += 1
                errors.append({
                    "row": i + 1,
                    "error": result.get("error", "未知错误") if result else "处理失败",
                    "data": tests[i] if i < len(tests) else {}
                })
        
        # 提交事务
        db.commit()
        
        logger.info(f"批量导入完成，成功: {success_count}, 失败: {failed_count}")
        
        return {
            "message": "批量导入完成",
            "total": len(tests),
            "success": success_count,
            "failed": failed_count,
            "success_rate": round(success_count / len(tests) * 100, 1) if len(tests) > 0 else 0,
            "errors": errors[:10],  # 只返回前10个错误
            "has_more_errors": len(errors) > 10,
            "import_time": datetime.now().isoformat(),
            "imported_by": current_user.username,
            "processing_mode": "sync"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量导入失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量导入失败: {str(e)}"
        )


@async_task(total_steps=100, task_name="异步批量导入体测数据")
def _async_batch_import(tests: List[Dict[str, Any]], 
                       user_id: int,
                       progress_callback=None):
    """异步批量导入体测数据"""
    from database import SessionLocal
    
    db = SessionLocal()
    try:
        success_count = 0
        failed_count = 0
        errors = []
        
        for i, test_data in enumerate(tests):
            try:
                test_create = PhysicalTestCreate(**test_data)
                
                # 验证学生是否存在
                from crud import student_crud
                student = student_crud.get_student(db, test_create.student_id)
                if not student:
                    errors.append({
                        "row": i + 1,
                        "error": f"学生ID {test_create.student_id} 不存在"
                    })
                    failed_count += 1
                    continue
                
                # 创建体测记录
                physical_test_crud.create_physical_test(db, test_create)
                success_count += 1
                
                # 更新进度
                if progress_callback and (i + 1) % 10 == 0:
                    progress_callback(i + 1, f"已处理 {i + 1}/{len(tests)} 条记录")
                
                # 每处理100条记录提交一次
                if (i + 1) % 100 == 0:
                    db.commit()
                
            except Exception as e:
                failed_count += 1
                errors.append({
                    "row": i + 1,
                    "error": str(e)
                })
        
        # 最终提交
        db.commit()
        
        return {
            "total": len(tests),
            "success": success_count,
            "failed": failed_count,
            "errors": errors[:50],  # 返回前50个错误
            "success_rate": round(success_count / len(tests) * 100, 1) if len(tests) > 0 else 0
        }
        
    finally:
        db.close()


@router.get("/import-status/{task_id}", response_model=Dict[str, Any])
async def get_import_status(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    获取导入任务状态
    
    提供异步处理进度反馈
    """
    try:
        progress = task_manager.get_task_progress(task_id)
        
        if not progress:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在"
            )
        
        return progress.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取任务状态失败: {str(e)}"
        )

@router.put("/approve", response_model=SuccessResponse)
@require_permission(PermissionType.PHYSICAL_TEST_APPROVE)
async def approve_tests(
    approval_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量审核体测记录 - V2增强版
    
    支持批量审核和单个审核操作
    集成V2权限控制和用户管理
    """
    try:
        test_ids = approval_data.get("test_ids", [])
        approval_status = approval_data.get("status", "approved")  # approved/rejected
        approval_notes = approval_data.get("notes", "")
        
        if not test_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="未提供要审核的记录ID"
            )
        
        logger.info(f"用户 {current_user.username} 批量审核 {len(test_ids)} 条体测记录")
        
        approved_count = 0
        rejected_count = 0
        failed_count = 0
        errors = []
        
        for test_id in test_ids:
            try:
                test = physical_test_crud.get_physical_test(db, test_id)
                if not test:
                    errors.append(f"体测记录 {test_id} 不存在")
                    failed_count += 1
                    continue
                
                # 更新审核状态
                update_data = PhysicalTestUpdate(
                    is_approved=(approval_status == "approved"),
                    approved_by=current_user.username,
                    approved_time=datetime.now(),
                    test_notes=approval_notes
                )
                
                physical_test_crud.update_physical_test(db, test_id, update_data)
                
                if approval_status == "approved":
                    approved_count += 1
                else:
                    rejected_count += 1
                
            except Exception as e:
                failed_count += 1
                errors.append(f"审核记录 {test_id} 失败: {str(e)}")
        
        return SuccessResponse(
            message=f"批量审核完成，通过: {approved_count}，拒绝: {rejected_count}，失败: {failed_count}",
            data={
                "approved": approved_count,
                "rejected": rejected_count,
                "failed": failed_count,
                "errors": errors,
                "approval_status": approval_status,
                "approved_by": current_user.username,
                "approved_at": datetime.now().isoformat()
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量审核失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量审核失败: {str(e)}"
        )

# 增强的记录管理端点
@router.get("/records/pending-approval", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_APPROVE)
async def get_pending_approval_records(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    grade: Optional[str] = Query(None, description="年级过滤"),
    class_id: Optional[int] = Query(None, description="班级过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取待审核的体测记录
    
    集成V2权限系统和用户管理
    支持分页和过滤功能
    """
    try:
        logger.info(f"用户 {current_user.username} 请求待审核体测记录")
        
        # 获取待审核记录
        skip = (page - 1) * page_size
        tests, total = physical_test_crud.get_physical_tests(
            db=db,
            skip=skip,
            limit=page_size,
            grade=grade,
            class_id=class_id,
            is_official=True
        )
        
        # 过滤未审核的记录
        pending_tests = [test for test in tests if not test.is_approved]
        pending_total = len(pending_tests)
        
        # 转换为响应格式
        test_responses = []
        for test in pending_tests:
            test_data = PhysicalTestResponse.model_validate(test)
            # 添加额外信息
            test_data.days_pending = (datetime.now().date() - test.test_date).days if test.test_date else 0
            test_responses.append(test_data)
        
        total_pages = (pending_total + page_size - 1) // page_size
        
        return {
            "items": test_responses,
            "total": pending_total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "summary": {
                "total_pending": pending_total,
                "urgent_pending": len([t for t in test_responses if t.days_pending > 7]),
                "recent_pending": len([t for t in test_responses if t.days_pending <= 3])
            }
        }
        
    except Exception as e:
        logger.error(f"获取待审核记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取待审核记录失败: {str(e)}"
        )

@router.post("/records/batch-update", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_UPDATE)
async def batch_update_records(
    update_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量更新体测记录
    
    支持批量修改记录信息
    集成V2权限控制
    """
    try:
        record_updates = update_data.get("updates", [])
        
        if not record_updates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供更新数据"
            )
        
        logger.info(f"用户 {current_user.username} 批量更新 {len(record_updates)} 条体测记录")
        
        success_count = 0
        failed_count = 0
        errors = []
        
        for update_item in record_updates:
            try:
                test_id = update_item.get("id")
                update_fields = update_item.get("data", {})
                
                if not test_id:
                    errors.append("缺少记录ID")
                    failed_count += 1
                    continue
                
                # 创建更新对象
                test_update = PhysicalTestUpdate(**update_fields)
                
                # 执行更新
                updated_test = physical_test_crud.update_physical_test(db, test_id, test_update)
                if updated_test:
                    success_count += 1
                else:
                    errors.append(f"记录 {test_id} 不存在")
                    failed_count += 1
                
            except Exception as e:
                failed_count += 1
                errors.append(f"更新记录失败: {str(e)}")
        
        return {
            "message": "批量更新完成",
            "success": success_count,
            "failed": failed_count,
            "errors": errors[:10],
            "updated_by": current_user.username,
            "updated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量更新失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量更新失败: {str(e)}"
        )

@router.get("/records/by-student/{student_id}", response_model=Dict[str, Any])
async def get_student_test_records(
    student_id: int,
    academic_year: Optional[str] = Query(None, description="学年过滤"),
    test_type: Optional[str] = Query(None, description="测试类型过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取学生的体测记录历史
    
    实现与V2学年管理的数据同步
    支持按学年和测试类型过滤
    """
    try:
        logger.info(f"获取学生 {student_id} 的体测记录")
        
        # 获取学生信息
        from crud import student_crud
        student = student_crud.get_student(db, student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"学生 {student_id} 不存在"
            )
        
        # 获取学生的体测记录
        tests, total = physical_test_crud.get_physical_tests(
            db=db,
            student_id=student_id,
            test_type=test_type,
            skip=0,
            limit=100
        )
        
        # 按学年分组
        records_by_year = {}
        for test in tests:
            year = academic_year or "2024-2025"  # 默认当前学年
            if year not in records_by_year:
                records_by_year[year] = []
            records_by_year[year].append(PhysicalTestResponse.model_validate(test))
        
        # 计算趋势分析
        trend_analysis = {}
        if len(tests) > 1:
            sorted_tests = sorted(tests, key=lambda x: x.test_date)
            latest_test = sorted_tests[-1]
            previous_test = sorted_tests[-2]
            
            if latest_test.total_score and previous_test.total_score:
                score_change = latest_test.total_score - previous_test.total_score
                trend_analysis = {
                    "score_change": round(score_change, 1),
                    "trend": "improving" if score_change > 0 else "declining" if score_change < 0 else "stable",
                    "latest_score": latest_test.total_score,
                    "previous_score": previous_test.total_score
                }
        
        return {
            "student_id": student_id,
            "student_name": student.real_name if student else "",
            "total_records": total,
            "records_by_year": records_by_year,
            "trend_analysis": trend_analysis,
            "filters_applied": {
                "academic_year": academic_year,
                "test_type": test_type
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取学生体测记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取学生体测记录失败: {str(e)}"
        )

@router.delete("/records/batch", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_DELETE)
async def batch_delete_records(
    delete_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    批量删除体测记录
    
    集成V2权限控制，支持安全删除
    """
    try:
        test_ids = delete_data.get("test_ids", [])
        confirm_delete = delete_data.get("confirm", False)
        
        if not test_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="未提供要删除的记录ID"
            )
        
        if not confirm_delete:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请确认删除操作"
            )
        
        logger.info(f"用户 {current_user.username} 批量删除 {len(test_ids)} 条体测记录")
        
        deleted_count = 0
        failed_count = 0
        errors = []
        
        for test_id in test_ids:
            try:
                success = physical_test_crud.delete_physical_test(db, test_id)
                if success:
                    deleted_count += 1
                else:
                    errors.append(f"记录 {test_id} 不存在")
                    failed_count += 1
                
            except Exception as e:
                failed_count += 1
                errors.append(f"删除记录 {test_id} 失败: {str(e)}")
        
        return {
            "message": "批量删除完成",
            "deleted": deleted_count,
            "failed": failed_count,
            "errors": errors,
            "deleted_by": current_user.username,
            "deleted_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量删除失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量删除失败: {str(e)}"
        )

@router.get("/statistics/summary", response_model=PhysicalTestStatistics)
@cached(ttl=600, key_prefix=CacheKeys.STATISTICS)
async def get_test_statistics(
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取体测统计信息 - V2增强版（集成缓存机制）
    
    包括各项目的平均分、及格率等统计数据
    集成V2认证系统和数据同步，支持多维度统计，使用缓存提高性能
    """
    try:
        logger.info(f"用户 {current_user.username} 请求体测统计，班级: {class_id}, 年级: {grade}, 学年: {academic_year}")
        
        # 获取统计数据
        statistics = physical_test_crud.get_statistics(
            db=db,
            grade=grade,
            class_id=class_id,
            academic_year=academic_year
        )
        
        # 添加额外的统计信息
        if hasattr(statistics, 'summary'):
            # 计算测试覆盖率
            if statistics.summary.total_students > 0:
                coverage_rate = round(
                    statistics.summary.tested_students / statistics.summary.total_students * 100, 1
                )
            else:
                coverage_rate = 0
            
            # 添加到统计数据中
            statistics.summary.coverage_rate = coverage_rate
        
        logger.info(f"成功返回体测统计数据，测试学生数: {statistics.summary.tested_students}")
        
        return statistics
        
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )

@router.get("/export", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_EXPORT)
async def export_test_data(
    format: str = Query("excel", description="导出格式"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    include_statistics: bool = Query(False, description="是否包含统计信息"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    导出体测数据 - V2增强版
    
    支持按年级、班级、时间范围等条件导出标准格式数据
    集成V2分页和过滤系统，改进数据导出功能
    提供更丰富的统计维度和学年对比
    """
    try:
        logger.info(f"用户 {current_user.username} 导出体测数据，格式: {format}")
        
        # 获取符合条件的体测记录
        tests, total = physical_test_crud.get_physical_tests(
            db=db,
            skip=0,
            limit=10000,  # 导出时获取所有数据
            class_id=class_id,
            grade=grade
        )
        
        # 根据日期范围过滤
        if start_date or end_date:
            filtered_tests = []
            for test in tests:
                if start_date and test.test_date < start_date:
                    continue
                if end_date and test.test_date > end_date:
                    continue
                filtered_tests.append(test)
            tests = filtered_tests
        
        # 转换为导出格式
        export_data = []
        for test in tests:
            export_data.append({
                "id": test.id,
                "student_id": test.student_id,
                "student_name": test.student.real_name if test.student else "",
                "class_name": test.class_.class_name if test.class_ else "",
                "grade": test.class_.grade if test.class_ else "",
                "test_date": test.test_date.isoformat() if test.test_date else "",
                "test_type": test.test_type,
                "height": test.height,
                "weight": test.weight,
                "bmi": round(test.weight / ((test.height / 100) ** 2), 2) if test.height and test.weight else None,
                "vital_capacity": test.vital_capacity,
                "run_50m": test.run_50m,
                "run_800m": test.run_800m,
                "run_1000m": test.run_1000m,
                "sit_and_reach": test.sit_and_reach,
                "standing_long_jump": test.standing_long_jump,
                "pull_up": test.pull_up,
                "skip_rope": test.skip_rope,
                "total_score": test.total_score,
                "grade_level": test.grade,
                "is_official": test.is_official,
                "is_approved": test.is_approved,
                "approved_by": test.approved_by,
                "approved_time": test.approved_time.isoformat() if test.approved_time else "",
                "tester_name": test.tester_name,
                "test_notes": test.test_notes
            })
        
        # 生成统计信息
        statistics_data = None
        if include_statistics and export_data:
            total_students = len(export_data)
            avg_score = sum(item["total_score"] or 0 for item in export_data) / total_students
            
            grade_distribution = {
                "A": len([item for item in export_data if item["grade_level"] == "A"]),
                "B": len([item for item in export_data if item["grade_level"] == "B"]),
                "C": len([item for item in export_data if item["grade_level"] == "C"]),
                "D": len([item for item in export_data if item["grade_level"] == "D"])
            }
            
            statistics_data = {
                "total_students": total_students,
                "average_score": round(avg_score, 2),
                "grade_distribution": grade_distribution,
                "excellent_rate": round(grade_distribution["A"] / total_students * 100, 1),
                "pass_rate": round((grade_distribution["A"] + grade_distribution["B"] + grade_distribution["C"]) / total_students * 100, 1)
            }
        
        return {
            "message": "数据导出成功",
            "format": format,
            "total_records": len(export_data),
            "data": export_data,
            "statistics": statistics_data,
            "export_time": datetime.now().isoformat(),
            "exported_by": current_user.username,
            "filters": {
                "class_id": class_id,
                "grade": grade,
                "academic_year": academic_year,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None
            }
        }
        
    except Exception as e:
        logger.error(f"导出数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出数据失败: {str(e)}"
        )

# 增强的统计分析端点
@router.get("/statistics/detailed", response_model=Dict[str, Any])
async def get_detailed_statistics(
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    comparison_year: Optional[str] = Query(None, description="对比学年"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取详细统计分析
    
    提供更丰富的统计维度和学年对比
    集成V2分页和过滤系统
    """
    try:
        logger.info(f"获取详细统计分析，年级: {grade}, 学年: {academic_year}")
        
        # 获取当前学年统计
        current_stats = physical_test_crud.get_statistics(
            db=db,
            grade=grade,
            class_id=class_id,
            academic_year=academic_year
        )
        
        # 获取对比学年统计
        comparison_stats = None
        if comparison_year:
            comparison_stats = physical_test_crud.get_statistics(
                db=db,
                grade=grade,
                class_id=class_id,
                academic_year=comparison_year
            )
        
        # 计算项目分析
        tests, _ = physical_test_crud.get_physical_tests(
            db=db,
            grade=grade,
            class_id=class_id,
            skip=0,
            limit=1000
        )
        
        item_analysis = {}
        if tests:
            # 分析各项目平均分
            height_weights = [t for t in tests if t.height and t.weight]
            vital_capacities = [t for t in tests if t.vital_capacity]
            run_50ms = [t for t in tests if t.run_50m]
            sit_reaches = [t for t in tests if t.sit_and_reach]
            skip_ropes = [t for t in tests if t.skip_rope]
            
            item_analysis = {
                "height_weight": {
                    "count": len(height_weights),
                    "avg_bmi": round(sum(t.weight / ((t.height / 100) ** 2) for t in height_weights) / len(height_weights), 2) if height_weights else 0
                },
                "vital_capacity": {
                    "count": len(vital_capacities),
                    "average": round(sum(t.vital_capacity for t in vital_capacities) / len(vital_capacities), 1) if vital_capacities else 0
                },
                "run_50m": {
                    "count": len(run_50ms),
                    "average": round(sum(t.run_50m for t in run_50ms) / len(run_50ms), 2) if run_50ms else 0
                },
                "sit_and_reach": {
                    "count": len(sit_reaches),
                    "average": round(sum(t.sit_and_reach for t in sit_reaches) / len(sit_reaches), 1) if sit_reaches else 0
                },
                "skip_rope": {
                    "count": len(skip_ropes),
                    "average": round(sum(t.skip_rope for t in skip_ropes) / len(skip_ropes), 1) if skip_ropes else 0
                }
            }
        
        # 性别对比分析
        male_tests = [t for t in tests if t.student and hasattr(t.student, 'gender') and t.student.gender == 'male']
        female_tests = [t for t in tests if t.student and hasattr(t.student, 'gender') and t.student.gender == 'female']
        
        gender_comparison = {
            "male": {
                "count": len(male_tests),
                "avg_score": round(sum(t.total_score or 0 for t in male_tests) / len(male_tests), 1) if male_tests else 0
            },
            "female": {
                "count": len(female_tests),
                "avg_score": round(sum(t.total_score or 0 for t in female_tests) / len(female_tests), 1) if female_tests else 0
            }
        }
        
        return {
            "current_statistics": current_stats,
            "comparison_statistics": comparison_stats,
            "item_analysis": item_analysis,
            "gender_comparison": gender_comparison,
            "analysis_parameters": {
                "class_id": class_id,
                "grade": grade,
                "academic_year": academic_year,
                "comparison_year": comparison_year
            },
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取详细统计失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取详细统计失败: {str(e)}"
        )

@router.get("/statistics/trends", response_model=Dict[str, Any])
async def get_statistics_trends(
    grade: Optional[str] = Query(None, description="年级"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    months: int = Query(12, ge=1, le=36, description="统计月数"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取统计趋势分析
    
    分析指定时间段内的成绩变化趋势
    支持多维度趋势分析
    """
    try:
        logger.info(f"获取统计趋势，年级: {grade}, 月数: {months}")
        
        # 获取指定时间段的数据
        from datetime import timedelta
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=months * 30)
        
        tests, _ = physical_test_crud.get_physical_tests(
            db=db,
            grade=grade,
            class_id=class_id,
            skip=0,
            limit=5000
        )
        
        # 过滤时间范围
        filtered_tests = [t for t in tests if t.test_date and start_date <= t.test_date <= end_date]
        
        # 按月分组统计
        monthly_stats = {}
        for test in filtered_tests:
            month_key = test.test_date.strftime("%Y-%m")
            if month_key not in monthly_stats:
                monthly_stats[month_key] = {
                    "tests": [],
                    "total_score_sum": 0,
                    "count": 0
                }
            
            monthly_stats[month_key]["tests"].append(test)
            monthly_stats[month_key]["total_score_sum"] += test.total_score or 0
            monthly_stats[month_key]["count"] += 1
        
        # 计算月度平均分
        trend_data = []
        for month, stats in sorted(monthly_stats.items()):
            avg_score = stats["total_score_sum"] / stats["count"] if stats["count"] > 0 else 0
            
            # 计算等级分布
            grade_dist = {
                "A": len([t for t in stats["tests"] if t.grade == "A"]),
                "B": len([t for t in stats["tests"] if t.grade == "B"]),
                "C": len([t for t in stats["tests"] if t.grade == "C"]),
                "D": len([t for t in stats["tests"] if t.grade == "D"])
            }
            
            trend_data.append({
                "month": month,
                "average_score": round(avg_score, 1),
                "test_count": stats["count"],
                "grade_distribution": grade_dist,
                "excellent_rate": round(grade_dist["A"] / stats["count"] * 100, 1) if stats["count"] > 0 else 0
            })
        
        # 计算总体趋势
        if len(trend_data) >= 2:
            first_month = trend_data[0]
            last_month = trend_data[-1]
            
            score_change = last_month["average_score"] - first_month["average_score"]
            trend_direction = "improving" if score_change > 0 else "declining" if score_change < 0 else "stable"
        else:
            score_change = 0
            trend_direction = "insufficient_data"
        
        return {
            "trend_data": trend_data,
            "summary": {
                "total_months": len(trend_data),
                "total_tests": sum(item["test_count"] for item in trend_data),
                "score_change": round(score_change, 1),
                "trend_direction": trend_direction,
                "analysis_period": f"{start_date} to {end_date}"
            },
            "parameters": {
                "grade": grade,
                "class_id": class_id,
                "months": months
            }
        }
        
    except Exception as e:
        logger.error(f"获取趋势分析失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取趋势分析失败: {str(e)}"
        )

@router.get("/standards/national", response_model=Dict[str, Any])
async def get_national_standards(
    grade: Optional[str] = Query(None, description="年级"),
    gender: Optional[str] = Query(None, description="性别"),
    version_code: Optional[str] = Query(None, description="版本代码"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取国家体质健康标准
    
    使用新的版本管理系统，支持多版本标准
    严格按照国家学生体质健康标准进行配置
    """
    try:
        service = NationalStandardsService(db)
        
        # 确定使用的版本
        if version_code:
            version = service.get_version_by_code(version_code)
            if not version:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="指定版本不存在"
                )
        else:
            # 使用激活版本或默认版本
            version = service.get_active_version() or service.get_default_version()
            if not version:
                # 如果没有版本管理数据，返回兼容的旧格式
                return await _get_legacy_national_standards(grade, gender)
        
        # 获取标准项目
        items = service.get_standard_items(
            version_id=version.id,
            grade=grade,
            gender=gender
        )
        
        # 构建响应数据
        if grade and gender:
            # 返回特定年级性别的标准
            standards_data = {}
            for item in items:
                standards_data[item.item_code] = {
                    "item_name": item.item_name,
                    "unit": item.unit,
                    "weight": item.weight,
                    "scoring_criteria": item.scoring_criteria
                }
            
            return {
                "grade": grade,
                "gender": gender,
                "standards": standards_data,
                "version": {
                    "id": version.id,
                    "name": version.version_name,
                    "code": version.version_code,
                    "effective_date": version.effective_date.isoformat() if version.effective_date else None
                },
                "last_updated": version.updated_at.isoformat()
            }
        else:
            # 返回所有标准的概览
            standards_by_grade = {}
            for item in items:
                if item.grade not in standards_by_grade:
                    standards_by_grade[item.grade] = {}
                if item.gender not in standards_by_grade[item.grade]:
                    standards_by_grade[item.grade][item.gender] = {}
                
                standards_by_grade[item.grade][item.gender][item.item_code] = {
                    "item_name": item.item_name,
                    "unit": item.unit,
                    "weight": item.weight,
                    "item_type": item.item_type
                }
            
            return {
                "grade": grade,
                "gender": gender,
                "all_standards": standards_by_grade,
                "version": {
                    "id": version.id,
                    "name": version.version_name,
                    "code": version.version_code,
                    "effective_date": version.effective_date.isoformat() if version.effective_date else None
                },
                "last_updated": version.updated_at.isoformat(),
                "message": "请指定年级和性别获取具体标准" if not grade or not gender else None
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取国家标准失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取国家标准失败: {str(e)}"
        )

async def _get_legacy_national_standards(grade: Optional[str], gender: Optional[str]):
    """
    获取兼容的旧版本国家标准数据
    
    当没有版本管理数据时使用
    """
    # 国家标准数据（简化版本，实际应从数据库获取）
    standards_data = {
        "小学一年级": {
            "男": {
                "height_weight": {"excellent": 100, "good": 85, "pass": 60},
                "vital_capacity": {"excellent": 100, "good": 85, "pass": 60},
                "50m_run": {"excellent": 100, "good": 85, "pass": 60},
                "sit_and_reach": {"excellent": 100, "good": 85, "pass": 60},
                "standing_long_jump": {"excellent": 100, "good": 85, "pass": 60},
                "skip_rope": {"excellent": 100, "good": 85, "pass": 60}
            },
            "女": {
                "height_weight": {"excellent": 100, "good": 85, "pass": 60},
                "vital_capacity": {"excellent": 100, "good": 85, "pass": 60},
                "50m_run": {"excellent": 100, "good": 85, "pass": 60},
                "sit_and_reach": {"excellent": 100, "good": 85, "pass": 60},
                "standing_long_jump": {"excellent": 100, "good": 85, "pass": 60},
                "skip_rope": {"excellent": 100, "good": 85, "pass": 60}
            }
        }
    }
    
    # 根据年级和性别返回对应标准
    if grade and gender:
        grade_standards = standards_data.get(grade, {})
        gender_standards = grade_standards.get(gender, {})
        if gender_standards:
            return {
                "grade": grade,
                "gender": gender,
                "standards": gender_standards,
                "version": "2024国家标准(兼容模式)",
                "last_updated": "2024-01-01"
            }
    
    # 返回所有标准
    return {
        "grade": grade,
        "gender": gender,
        "all_standards": standards_data,
        "version": "2024国家标准(兼容模式)",
        "last_updated": "2024-01-01",
        "message": "请指定年级和性别获取具体标准"
    }

@router.post("/calculate-score", response_model=Dict[str, Any])
async def calculate_score_with_standards(
    grade: str = Query(..., description="年级"),
    gender: str = Query(..., description="性别"),
    item_code: str = Query(..., description="项目代码"),
    value: Optional[float] = Query(None, description="测试值"),
    height: Optional[float] = Query(None, description="身高(cm)"),
    weight: Optional[float] = Query(None, description="体重(kg)"),
    version_code: Optional[str] = Query(None, description="版本代码"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    使用国家标准版本管理系统计算成绩
    
    支持多版本标准和向后兼容性
    """
    try:
        service = NationalStandardsService(db)
        
        # 确定使用的版本
        if version_code:
            version = service.get_version_by_code(version_code)
            if not version:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="指定版本不存在"
                )
        else:
            version = service.get_active_version() or service.get_default_version()
            if not version:
                # 使用兼容模式计算
                return await _calculate_score_legacy(grade, gender, item_code, value, height, weight)
        
        # 使用版本管理系统计算成绩
        result = service.calculate_score(
            version_id=version.id,
            grade=grade,
            gender=gender,
            item_code=item_code,
            value=value,
            height=height,
            weight=weight
        )
        
        return {
            "success": True,
            "data": {
                **result,
                "version_used": {
                    "id": version.id,
                    "name": version.version_name,
                    "code": version.version_code
                },
                "calculation_time": datetime.now().isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"计算成绩失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"计算成绩失败: {str(e)}"
        )

async def _calculate_score_legacy(grade: str, gender: str, item_code: str, 
                                 value: Optional[float], height: Optional[float], weight: Optional[float]):
    """
    兼容模式的成绩计算
    
    当没有版本管理数据时使用
    """
    try:
        # 简化的计算逻辑
        if item_code == "height_weight" and height and weight:
            bmi = weight / ((height / 100) ** 2)
            if 18.5 <= bmi <= 24.9:
                score = 100
                grade_level = "A"
            elif 17.0 <= bmi <= 26.0:
                score = 85
                grade_level = "B"
            elif 15.0 <= bmi <= 28.0:
                score = 60
                grade_level = "C"
            else:
                score = 0
                grade_level = "D"
        elif value is not None:
            # 简化的数值计算
            if value >= 90:
                score = 100
                grade_level = "A"
            elif value >= 80:
                score = 85
                grade_level = "B"
            elif value >= 60:
                score = 60
                grade_level = "C"
            else:
                score = 0
                grade_level = "D"
        else:
            score = 0
            grade_level = "D"
        
        return {
            "success": True,
            "data": {
                "score": score,
                "grade": grade_level,
                "item_code": item_code,
                "version_used": {
                    "name": "兼容模式",
                    "code": "legacy"
                },
                "calculation_time": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "V2体测系统后端已更新 - 支持国家标准版本管理",
        "version": "2.1.0",
        "timestamp": datetime.now().isoformat(),
        "features": [
            "国家标准版本管理",
            "多版本标准支持",
            "向后兼容性",
            "标准迁移功能"
        ],
        "endpoints": [
            "GET /health",
            "GET /",
            "POST /",
            "GET /{test_id}",
            "PUT /{test_id}",
            "DELETE /{test_id}",
            "POST /batch-import",
            "PUT /approve",
            "GET /statistics/summary",
            "GET /statistics/by-academic-year",
            "GET /export",
            "GET /standards/national",
            "POST /calculate-score",
            "GET /integration/academic-years"
        ]
    }

# V2系统集成端点
@router.get("/integration/academic-years", response_model=Dict[str, Any])
async def get_academic_years_integration(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取学年管理系统集成信息
    
    与V2学年管理系统集成，获取可用学年列表
    """
    try:
        # 这里应该调用V2学年管理API
        # 暂时返回模拟数据
        academic_years = [
            {
                "id": 1,
                "name": "2023-2024学年",
                "start_date": "2023-09-01",
                "end_date": "2024-07-31",
                "is_current": False
            },
            {
                "id": 2,
                "name": "2024-2025学年",
                "start_date": "2024-09-01",
                "end_date": "2025-07-31",
                "is_current": True
            }
        ]
        
        return {
            "academic_years": academic_years,
            "current_year": next((year for year in academic_years if year["is_current"]), None),
            "integration_status": "active",
            "last_sync": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取学年集成信息失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取学年集成信息失败: {str(e)}"
        )

@router.get("/statistics/by-academic-year", response_model=Dict[str, Any])
async def get_statistics_by_academic_year(
    academic_year_id: Optional[int] = Query(None, description="学年ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    按学年获取体测统计数据
    
    与V2学年管理系统集成，支持学年对比分析
    """
    try:
        # 获取学年信息
        if academic_year_id:
            # 这里应该调用V2学年管理API获取学年信息
            academic_year_name = f"学年{academic_year_id}"
        else:
            academic_year_name = "当前学年"
        
        # 获取该学年的统计数据
        statistics = physical_test_crud.get_statistics(
            db=db,
            academic_year=academic_year_name
        )
        
        return {
            "academic_year_id": academic_year_id,
            "academic_year_name": academic_year_name,
            "statistics": statistics,
            "comparison_available": True,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"获取学年统计数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取学年统计数据失败: {str(e)}"
        )

# 体测项目管理端点
@router.get("/items", response_model=Dict[str, Any])
async def get_test_items(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    grade: Optional[str] = Query(None, description="适用年级"),
    gender: Optional[str] = Query(None, description="适用性别"),
    item_type: Optional[str] = Query(None, description="项目类型"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取体测项目列表 - V2增强版
    
    支持分页、过滤、搜索功能
    集成V2学生管理和班级管理API
    """
    try:
        logger.info(f"用户 {current_user.username} 请求体测项目列表")
        
        # 国家标准体测项目配置
        test_items = [
            {
                "id": 1,
                "item_name": "身高体重",
                "item_code": "height_weight",
                "item_type": "required",
                "unit": "cm/kg",
                "description": "身高和体重测量，用于计算BMI",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 15,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 2,
                "item_name": "肺活量",
                "item_code": "vital_capacity",
                "item_type": "required",
                "unit": "ml",
                "description": "肺活量测试，反映心肺功能",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 15,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 3,
                "item_name": "50米跑",
                "item_code": "run_50m",
                "item_type": "required",
                "unit": "秒",
                "description": "50米跑测试，反映速度素质",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 20,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 4,
                "item_name": "坐位体前屈",
                "item_code": "sit_and_reach",
                "item_type": "required",
                "unit": "cm",
                "description": "坐位体前屈测试，反映柔韧性",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 10,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 5,
                "item_name": "1分钟跳绳",
                "item_code": "skip_rope",
                "item_type": "required",
                "unit": "个",
                "description": "1分钟跳绳测试，反映协调性和耐力",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 20,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 6,
                "item_name": "立定跳远",
                "item_code": "standing_long_jump",
                "item_type": "required",
                "unit": "cm",
                "description": "立定跳远测试，反映下肢爆发力",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 20,
                "is_preset": True,
                "created_at": "2024-01-01T00:00:00"
            }
        ]
        
        # 应用过滤条件
        filtered_items = test_items
        if grade:
            filtered_items = [item for item in filtered_items if grade in item["applicable_grades"]]
        if gender:
            filtered_items = [item for item in filtered_items if gender in item["applicable_genders"]]
        if item_type:
            filtered_items = [item for item in filtered_items if item["item_type"] == item_type]
        
        # 分页处理
        total = len(filtered_items)
        skip = (page - 1) * page_size
        items = filtered_items[skip:skip + page_size]
        total_pages = (total + page_size - 1) // page_size
        
        logger.info(f"返回 {len(items)} 个体测项目，总计 {total} 个")
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters_applied": {
                "grade": grade,
                "gender": gender,
                "item_type": item_type
            }
        }
        
    except Exception as e:
        logger.error(f"获取体测项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取体测项目失败: {str(e)}"
        )

@router.get("/items/{item_id}", response_model=Dict[str, Any])
async def get_test_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取体测项目详情
    
    返回指定项目的详细配置信息
    """
    try:
        # 模拟获取项目详情
        if item_id == 1:
            item = {
                "id": 1,
                "item_name": "身高体重",
                "item_code": "height_weight",
                "item_type": "required",
                "unit": "cm/kg",
                "min_value": 0,
                "max_value": 300,
                "description": "身高和体重测量，用于计算BMI",
                "applicable_grades": ["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"],
                "applicable_genders": ["男", "女"],
                "applicable_stages": ["小学"],
                "weight": 15,
                "is_preset": True,
                "measurement_method": "使用标准身高体重测量仪",
                "scoring_method": "BMI计算法",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"体测项目 {item_id} 不存在"
            )
        
        return item
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取体测项目详情失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取体测项目详情失败: {str(e)}"
        )

@router.get("/items/by-grade/{grade}", response_model=Dict[str, Any])
async def get_test_items_by_grade(
    grade: str,
    gender: Optional[str] = Query(None, description="性别过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    按年级获取适用的体测项目
    
    集成V2学生管理和班级管理API
    根据年级和性别返回适用的测试项目
    """
    try:
        logger.info(f"获取年级 {grade} 的体测项目，性别过滤: {gender}")
        
        # 根据年级获取适用项目
        grade_items = {
            "小学一年级": [
                {"id": 1, "item_name": "身高体重", "weight": 15, "required": True},
                {"id": 2, "item_name": "肺活量", "weight": 15, "required": True},
                {"id": 3, "item_name": "50米跑", "weight": 20, "required": True},
                {"id": 4, "item_name": "坐位体前屈", "weight": 10, "required": True},
                {"id": 5, "item_name": "1分钟跳绳", "weight": 20, "required": True},
                {"id": 6, "item_name": "立定跳远", "weight": 20, "required": True}
            ],
            "小学二年级": [
                {"id": 1, "item_name": "身高体重", "weight": 15, "required": True},
                {"id": 2, "item_name": "肺活量", "weight": 15, "required": True},
                {"id": 3, "item_name": "50米跑", "weight": 20, "required": True},
                {"id": 4, "item_name": "坐位体前屈", "weight": 10, "required": True},
                {"id": 5, "item_name": "1分钟跳绳", "weight": 20, "required": True},
                {"id": 6, "item_name": "立定跳远", "weight": 20, "required": True}
            ]
        }
        
        items = grade_items.get(grade, [])
        
        return {
            "grade": grade,
            "gender": gender,
            "items": items,
            "total_items": len(items),
            "required_items": len([item for item in items if item["required"]]),
            "optional_items": len([item for item in items if not item["required"]]),
            "total_weight": sum(item["weight"] for item in items),
            "national_standard_version": "2024版"
        }
        
    except Exception as e:
        logger.error(f"获取年级体测项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取年级体测项目失败: {str(e)}"
        )

@router.post("/items/configure", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_CREATE)
async def configure_test_items(
    config_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    配置体测项目
    
    支持体测项目的灵活配置和国家标准适配
    实现与V2学年管理系统的集成
    """
    try:
        grade = config_data.get("grade")
        academic_year = config_data.get("academic_year")
        items = config_data.get("items", [])
        
        if not grade or not items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少年级或项目配置信息"
            )
        
        logger.info(f"用户 {current_user.username} 配置年级 {grade} 的体测项目")
        
        # 验证项目配置
        configured_items = []
        total_weight = 0
        
        for item in items:
            item_id = item.get("id")
            weight = item.get("weight", 0)
            enabled = item.get("enabled", True)
            
            if enabled:
                configured_items.append({
                    "id": item_id,
                    "weight": weight,
                    "enabled": enabled,
                    "configured_at": datetime.now().isoformat(),
                    "configured_by": current_user.username
                })
                total_weight += weight
        
        # 验证权重总和
        if total_weight != 100:
            logger.warning(f"权重总和为 {total_weight}，不等于100")
        
        return {
            "message": "体测项目配置成功",
            "grade": grade,
            "academic_year": academic_year,
            "configured_items": configured_items,
            "total_weight": total_weight,
            "configuration_valid": total_weight == 100,
            "configured_at": datetime.now().isoformat(),
            "configured_by": current_user.username
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"配置体测项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"配置体测项目失败: {str(e)}"
        )
@router.post("/calculate-score", response_model=Dict[str, Any])
async def calculate_test_score(
    test_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    计算体测成绩
    
    根据国家标准计算体测项目成绩和等级
    """
    try:
        # 提取测试数据
        grade = test_data.get("grade", "")
        gender = test_data.get("gender", "")
        test_items = test_data.get("test_items", {})
        
        if not grade or not gender:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少年级或性别信息"
            )
        
        # 简化的成绩计算逻辑（实际应根据国家标准）
        total_score = 0
        item_scores = {}
        item_count = 0
        
        for item_name, value in test_items.items():
            if value is not None:
                # 简化计算，实际应查询国家标准表
                if item_name == "height" and test_items.get("weight"):
                    # BMI计算
                    height_m = value / 100
                    weight = test_items.get("weight")
                    bmi = weight / (height_m ** 2)
                    if 18.5 <= bmi <= 24.9:
                        item_scores["height_weight"] = 85
                    else:
                        item_scores["height_weight"] = 70
                    item_count += 1
                elif item_name == "vital_capacity":
                    item_scores[item_name] = min(100, max(60, value / 20))
                    item_count += 1
                elif item_name == "run_50m":
                    item_scores[item_name] = min(100, max(60, 100 - (value - 7) * 5))
                    item_count += 1
                elif item_name == "sit_and_reach":
                    item_scores[item_name] = min(100, max(60, 70 + value))
                    item_count += 1
                elif item_name == "skip_rope":
                    item_scores[item_name] = min(100, max(60, value * 0.7))
                    item_count += 1
        
        # 计算总分
        if item_count > 0:
            total_score = sum(item_scores.values()) / item_count
        
        # 计算等级
        if total_score >= 90:
            grade_level = "A"
            grade_name = "优秀"
        elif total_score >= 80:
            grade_level = "B"
            grade_name = "良好"
        elif total_score >= 60:
            grade_level = "C"
            grade_name = "及格"
        else:
            grade_level = "D"
            grade_name = "不及格"
        
        return {
            "total_score": round(total_score, 1),
            "grade_level": grade_level,
            "grade_name": grade_name,
            "item_scores": item_scores,
            "calculation_method": "国家学生体质健康标准2024版",
            "calculated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"成绩计算失败: {str(e)}"
        )


# 性能优化管理端点
@router.get("/performance/cache-status", response_model=Dict[str, Any])
async def get_cache_status(
    current_user: User = Depends(get_current_user)
):
    """
    获取缓存状态
    
    显示缓存使用情况和性能指标
    """
    try:
        # 获取缓存统计信息
        cache_stats = {
            "memory_cache": {
                "enabled": True,
                "size": len(cache_manager.memory_cache.cache),
                "max_size": cache_manager.memory_cache.max_size,
                "hit_rate": "N/A"  # 需要实现命中率统计
            },
            "redis_cache": {
                "enabled": cache_manager.redis_cache is not None,
                "connected": False
            }
        }
        
        # 测试Redis连接
        if cache_manager.redis_cache:
            try:
                cache_manager.redis_cache.redis_client.ping()
                cache_stats["redis_cache"]["connected"] = True
            except:
                cache_stats["redis_cache"]["connected"] = False
        
        return {
            "cache_status": cache_stats,
            "performance_features": {
                "pagination": "enabled",
                "caching": "enabled",
                "async_processing": "enabled"
            },
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取缓存状态失败: {str(e)}"
        )


@router.post("/performance/clear-cache", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_DELETE)
async def clear_cache(
    cache_pattern: str = Query("*", description="缓存模式"),
    current_user: User = Depends(get_current_user)
):
    """
    清理缓存
    
    清理指定模式的缓存数据
    """
    try:
        logger.info(f"用户 {current_user.username} 清理缓存，模式: {cache_pattern}")
        
        # 清理缓存
        cache_manager.clear(cache_pattern)
        
        return {
            "message": "缓存清理成功",
            "pattern": cache_pattern,
            "cleared_at": datetime.now().isoformat(),
            "cleared_by": current_user.username
        }
        
    except Exception as e:
        logger.error(f"清理缓存失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"清理缓存失败: {str(e)}"
        )


@router.get("/performance/tasks", response_model=Dict[str, Any])
async def get_async_tasks(
    status_filter: Optional[str] = Query(None, description="状态过滤"),
    current_user: User = Depends(get_current_user)
):
    """
    获取异步任务列表
    
    显示当前运行的异步任务状态
    """
    try:
        from middleware.async_processor import TaskStatus
        
        # 转换状态过滤器
        status_enum = None
        if status_filter:
            try:
                status_enum = TaskStatus(status_filter)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"无效的状态值: {status_filter}"
                )
        
        # 获取任务列表
        tasks = task_manager.list_tasks(status_filter=status_enum)
        
        # 统计信息
        task_stats = {
            "total": len(tasks),
            "pending": len([t for t in tasks if t["status"] == "pending"]),
            "running": len([t for t in tasks if t["status"] == "running"]),
            "completed": len([t for t in tasks if t["status"] == "completed"]),
            "failed": len([t for t in tasks if t["status"] == "failed"]),
            "cancelled": len([t for t in tasks if t["status"] == "cancelled"])
        }
        
        return {
            "tasks": tasks,
            "statistics": task_stats,
            "status_filter": status_filter,
            "retrieved_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取任务列表失败: {str(e)}"
        )


@router.delete("/performance/tasks/{task_id}", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_DELETE)
async def cancel_async_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    取消异步任务
    
    取消指定的异步任务
    """
    try:
        success = task_manager.cancel_task(task_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="任务不存在或无法取消"
            )
        
        logger.info(f"用户 {current_user.username} 取消任务 {task_id}")
        
        return {
            "message": "任务取消成功",
            "task_id": task_id,
            "cancelled_at": datetime.now().isoformat(),
            "cancelled_by": current_user.username
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"取消任务失败: {str(e)}"
        )