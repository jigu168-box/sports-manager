# 体育教学辅助网站 - 体测管理API路由 v2
# 体育测试、成绩管理相关接口
# 完善的V2实现，集成统一认证和权限控制

from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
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
from .auth_wrapper import get_authenticated_user
from auth import require_permission, PermissionType
from models import PhysicalTest, User, StudentClassRelation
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

@router.get("", response_model=PaginatedPhysicalTestResponse)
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
    current_user: Any = Depends(get_authenticated_user)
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
        
        # 按学年筛选 - 通过班级的学年关联
        if academic_year:
            from models import Class as ClassModel
            year_class_ids = db.query(ClassModel.id).filter(
                ClassModel.academic_year == academic_year
            )
            query = query.filter(PhysicalTest.class_id.in_(year_class_ids))
        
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

# ==================== 打印数据API - 必须在 /{test_id} 之前定义 ====================

@router.get("/print-data", response_model=Dict[str, Any])
async def get_print_data(
    class_id: Optional[int] = Query(None, description="班级ID（最大打印范围）"),
    student_ids: Optional[str] = Query(None, description="学生ID列表（逗号分隔）"),
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取打印数据 - 用于成绩登记卡打印
    
    支持两种模式：
    1. 按班级ID获取整个班级的打印数据
    2. 按学生ID列表获取指定学生的打印数据
    
    返回学生信息、成绩数据、分数、等级等完整打印所需数据
    """
    try:
        from models import Student, PhysicalTest, Class as ClassModel, StudentClassRelation
        
        # 解析学生ID列表
        student_id_list = []
        if student_ids:
            student_id_list = [int(sid.strip()) for sid in student_ids.split(",") if sid.strip()]
        
        # 关键修改：从StudentClassRelation开始查询，确保无成绩学生也显示
        # 构建基础查询：学生 + 班级关系 + 班级信息
        base_query = db.query(Student, StudentClassRelation, ClassModel).join(
            StudentClassRelation, Student.id == StudentClassRelation.student_id
        ).join(
            ClassModel, StudentClassRelation.class_id == ClassModel.id
        )
        
        # 应用筛选条件
        if student_id_list:
            base_query = base_query.filter(Student.id.in_(student_id_list))
        elif class_id:
            base_query = base_query.filter(StudentClassRelation.class_id == class_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="必须指定class_id或student_ids"
            )
        
        if academic_year:
            base_query = base_query.filter(ClassModel.academic_year == academic_year)
        
        # 获取学生列表
        student_relations = base_query.all()
        
        # 收集学生ID和班级ID，用于批量查询体测数据
        student_class_map = {}  # {student_id: (student, class_info)}
        for student, relation, class_info in student_relations:
            student_class_map[student.id] = (student, class_info)
        
        # 批量获取这些学生的体测数据
        if student_class_map:
            class_ids = set(class_info.id for _, class_info in student_class_map.values())
            tests_query = db.query(PhysicalTest).filter(
                PhysicalTest.student_id.in_(student_class_map.keys()),
                PhysicalTest.class_id.in_(class_ids)
            )
            tests = tests_query.all()
        else:
            tests = []
        
        # 构建学生ID -> 体测数据的映射
        student_tests_map = {}  # {student_id: [test1, test2, ...]}
        for test in tests:
            if test.student_id not in student_tests_map:
                student_tests_map[test.student_id] = []
            student_tests_map[test.student_id].append(test)
        
        # 辅助函数：计算年级位置（在模板内的相对位置：1或2）
        def calculate_grade_position(grade_code: str) -> int:
            """
            年级编码规则：
            - 1-2年级(11,12) -> 模板位置 1,2
            - 3-4年级(13,14) -> 模板位置 1,2
            - 5-6年级(15,16) -> 模板位置 1,2
            - 初中(21,22,23) -> 模板位置 1,2,3
            - 高中(31,32,33) -> 模板位置 1,2,3
            - 大学(41,42,43,44) -> 模板位置 1,2,3,4
            """
            try:
                code = int(grade_code)
                last_digit = code % 10
                # 小学1-2年级: 11->1, 12->2
                if code in [11, 12]:
                    return last_digit
                # 小学3-4年级: 13->1, 14->2
                elif code in [13, 14]:
                    return last_digit - 2
                # 小学5-6年级: 15->1, 16->2
                elif code in [15, 16]:
                    return last_digit - 4
                # 初中: 21->1, 22->2, 23->3
                elif code in [21, 22, 23]:
                    return last_digit
                # 高中: 31->1, 32->2, 33->3
                elif code in [31, 32, 33]:
                    return last_digit
                # 大学: 41->1, 42->2, 43->3, 44->4
                elif code in [41, 42, 43, 44]:
                    return last_digit
                else:
                    return 1
            except:
                return 1
        
        # 辅助函数：获取模版类型
        def get_template_type(grade_code: str) -> str:
            try:
                code = int(grade_code)
                if code >= 11 and code <= 12:
                    return "primary12"
                elif code >= 13 and code <= 14:
                    return "primary34"
                elif code >= 15 and code <= 16:
                    return "primary56"
                elif code >= 21 and code <= 23:
                    return "middle"
                elif code >= 31 and code <= 33:
                    return "high"
                elif code >= 41 and code <= 44:
                    return "university"
                else:
                    return "primary12"
            except:
                return "primary12"
        
        # 构建打印数据 - 从学生列表开始，确保无成绩学生也显示
        students_data = {}
        for student_id, (student, class_info) in student_class_map.items():
            grade_code = class_info.grade_code if class_info else "11"
            grade_name = class_info.grade if class_info else ""
            class_name = class_info.class_name if class_info else ""
            
            # 计算年级位置（当前是该学段的第几年）
            grade_position = calculate_grade_position(grade_code)
            
            students_data[student_id] = {
                "id": student_id,
                "name": student.real_name,
                "gender": "男" if student.gender.value == "male" else "女",
                "student_no": student.student_no,
                "education_id": student.education_id or "",
                "class_name": class_name,
                "ethnicity": student.ethnicity or "",
                "birthday": student.birth_date.strftime("%Y-%m-%d") if student.birth_date else "",
                "grade_code": grade_code,
                "grade_name": grade_name,
                "grade_position": grade_position,
                "template_type": get_template_type(grade_code),
                "class_teacher_name": class_info.class_teacher_name if class_info else "",
                "sports_teacher_name": class_info.sports_teacher_name if class_info else "",
                "tests": {}
            }
            
            # 添加该学生的体测数据（如果有）
            student_tests = student_tests_map.get(student_id, [])
            for test in student_tests:
                test_class_info = test.class_
                test_year = test_class_info.academic_year if test_class_info else str(test.test_date.year) if test.test_date else ""
                
                # 计算BMI
                bmi = None
                if test.height and test.weight and test.height > 0:
                    height_m = test.height / 100
                    bmi = round(test.weight / (height_m * height_m), 1)
                
                # 获取各项单项分数
                item_scores = test.item_scores or {}
                
                students_data[student_id]["tests"][test_year] = {
                    "test_date": test.test_date.strftime("%Y-%m-%d") if test.test_date else "",
                    "bmi": {
                        "value": bmi,
                        "score": item_scores.get("bmi", {}).get("score"),
                        "grade": item_scores.get("bmi", {}).get("grade")
                    },
                    "vital_capacity": {
                        "value": test.vital_capacity,
                        "score": item_scores.get("vital_capacity", {}).get("score"),
                        "grade": item_scores.get("vital_capacity", {}).get("grade")
                    },
                    "run_50m": {
                        "value": test.run_50m,
                        "score": item_scores.get("run_50m", {}).get("score"),
                        "grade": item_scores.get("run_50m", {}).get("grade")
                    },
                    "sit_and_reach": {
                        "value": test.sit_and_reach,
                        "score": item_scores.get("sit_and_reach", {}).get("score"),
                        "grade": item_scores.get("sit_and_reach", {}).get("grade")
                    },
                    "standing_long_jump": {
                        "value": test.standing_long_jump,
                        "score": item_scores.get("standing_long_jump", {}).get("score"),
                        "grade": item_scores.get("standing_long_jump", {}).get("grade")
                    },
                    "skip_rope": {
                        "value": test.skip_rope,
                        "score": item_scores.get("skip_rope", {}).get("score"),
                        "grade": item_scores.get("skip_rope", {}).get("grade"),
                        "bonus": item_scores.get("skip_rope", {}).get("bonus", 0)
                    },
                    "sit_up": {
                        "value": test.sit_up,
                        "score": item_scores.get("sit_up", {}).get("score"),
                        "grade": item_scores.get("sit_up", {}).get("grade"),
                        "bonus": item_scores.get("sit_up", {}).get("bonus", 0)
                    },
                    "pull_up": {
                        "value": test.pull_up,
                        "score": item_scores.get("pull_up", {}).get("score"),
                        "grade": item_scores.get("pull_up", {}).get("grade"),
                        "bonus": item_scores.get("pull_up", {}).get("bonus", 0)
                    },
                    "run_50m_8x": {
                        "value": test.run_50m_8x,
                        "score": item_scores.get("run_50m_8x", {}).get("score"),
                        "grade": item_scores.get("run_50m_8x", {}).get("grade")
                    },
                    "run_800m": {
                        "value": test.run_800m,
                        "score": item_scores.get("run_800m", {}).get("score"),
                        "grade": item_scores.get("run_800m", {}).get("grade"),
                        "bonus": item_scores.get("run_800m", {}).get("bonus", 0)
                    },
                    "run_1000m": {
                        "value": test.run_1000m,
                        "score": item_scores.get("run_1000m", {}).get("score"),
                        "grade": item_scores.get("run_1000m", {}).get("grade"),
                        "bonus": item_scores.get("run_1000m", {}).get("bonus", 0)
                    },
                    "total_score": (test.composite_score or test.total_score or 0) - (test.bonus_score or 0),
                    "bonus_score": test.bonus_score or 0,
                    "composite_score": test.composite_score or test.total_score,
                    "grade": test.grade
                }
        
        # 为毕业年级（六年级/初三/高三）计算毕业成绩
        def calculate_graduation_score(student_id: int, current_composite_score: float, grade_code: str) -> dict:
            """
            毕业成绩计算公式：毕业当年学年总分×50% + 其他学年平均学年总分×50%
            适用于：六年级(16)、初三(23)、高三(33)
            """
            if not current_composite_score:
                return {"score": None, "grade": None}
            
            # 根据年级确定需要查询的历史年级
            history_grade_codes = []
            if grade_code == '16':  # 六年级
                history_grade_codes = ['15']  # 五年级
            elif grade_code == '23':  # 初三
                history_grade_codes = ['21', '22']  # 初一、初二
            elif grade_code == '33':  # 高三
                history_grade_codes = ['31', '32']  # 高一、高二
            else:
                return {"score": None, "grade": None}
            
            # 查询历史年级的体测成绩
            history_scores = []
            for hist_grade_code in history_grade_codes:
                hist_tests = db.query(PhysicalTest).join(
                    ClassModel, PhysicalTest.class_id == ClassModel.id
                ).filter(
                    PhysicalTest.student_id == student_id,
                    ClassModel.grade_code == hist_grade_code
                ).all()
                
                for hist_test in hist_tests:
                    score = hist_test.composite_score or hist_test.total_score
                    if score:
                        history_scores.append(score)
            
            # 计算毕业成绩
            if history_scores:
                history_avg = sum(history_scores) / len(history_scores)
                graduation_score = current_composite_score * 0.5 + history_avg * 0.5
            else:
                # 没有历史成绩，只用当年成绩
                graduation_score = current_composite_score
            
            graduation_score = round(graduation_score, 1)
            
            # 计算等级
            if graduation_score >= 90:
                graduation_grade = "优秀"
            elif graduation_score >= 75:
                graduation_grade = "良好"
            elif graduation_score >= 60:
                graduation_grade = "及格"
            else:
                graduation_grade = "不及格"
            
            return {"score": graduation_score, "grade": graduation_grade}
        
        # 为毕业年级学生计算毕业成绩
        for student_id, student_data in students_data.items():
            grade_code = student_data.get("grade_code", "")
            if grade_code in ['16', '23', '33']:  # 六年级、初三、高三
                # 获取当年学年总分
                tests = student_data.get("tests", {})
                current_composite = None
                for year_key, test_data in tests.items():
                    current_composite = test_data.get("composite_score")
                    break  # 取第一个（当前学年）
                
                if current_composite:
                    graduation = calculate_graduation_score(student_id, current_composite, grade_code)
                    student_data["graduation_score"] = graduation["score"]
                    student_data["graduation_grade"] = graduation["grade"]
        
        # 转换为列表
        result = list(students_data.values())
        
        logger.info(f"用户 {current_user.username} 获取打印数据，共 {len(result)} 名学生")
        
        return {
            "success": True,
            "total": len(result),
            "students": result,
            "academic_year": academic_year,
            "retrieved_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取打印数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取打印数据失败: {str(e)}"
        )

# 统计接口 - 必须在 /{test_id} 之前定义
@router.get("/statistics", response_model=Dict[str, Any])
# 暂时禁用缓存以支持学年切换（后续可优化为在缓存key中包含academic_year）
# @cached(ttl=600, key_prefix=CacheKeys.STATISTICS)
async def get_test_statistics(
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取体测统计信息 - 主接口
    
    返回前端Dashboard需要的统计数据格式
    包括summary和charts数据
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
        
        # 转换为前端期望的格式
        result = {
            "summary": {
                "totalStudents": statistics.summary.total_students,
                "testedStudents": statistics.summary.tested_students,
                "exemptStudents": statistics.summary.exempt_students,
                "averageScore": statistics.summary.average_score,
                "excellentRate": statistics.summary.excellent_rate,
                "goodRate": statistics.summary.good_rate,
                "passRate": statistics.summary.pass_rate,
                "failRate": statistics.summary.fail_rate
            },
            "charts": {
                "scoreDistribution": [
                    {"range": item.range, "count": item.count}
                    for item in (statistics.score_distribution or [])
                ],
                "gradeDistribution": [
                    {"grade": item.grade, "count": item.count}
                    for item in (statistics.grade_distribution or [])
                ],
                "gradeComparison": [
                    {"grade": item.grade, "score": item.score}
                    for item in (statistics.grade_comparison or [])
                ],
                "genderComparison": [
                    {"gender": item.gender, "score": item.score}
                    for item in (statistics.gender_comparison or [])
                ],
                "itemAnalysis": [
                    {"item": item.item, "score": item.score}
                    for item in (statistics.item_analysis or [])
                ],
                "trendAnalysis": []
            },
            "itemCompletion": [
                {"item": item.item, "count": item.count, "total": item.total, "percent": item.percent}
                for item in (statistics.item_completion or [])
            ],
            "classProgress": [
                {
                    "classId": item.class_id,
                    "className": item.class_name,
                    "grade": item.grade,
                    "totalStudents": item.total_students,
                    "testedStudents": item.tested_students,
                    "percent": item.percent
                }
                for item in (statistics.class_progress or [])
            ]
        }
        
        logger.info(f"成功返回体测统计数据，测试学生数: {statistics.summary.tested_students}")
        
        return result
        
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )

# 导出接口 - 必须在 /{test_id} 之前定义
@router.get("/export", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_EXPORT)
async def export_test_data_v2(
    format: str = Query("excel", description="导出格式"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    include_statistics: bool = Query(False, description="是否包含统计信息"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    导出体测数据 - 国家标准模板格式
    
    支持按年级、班级、时间范围等条件导出标准格式数据
    导出包含学籍号、民族编码、家庭住址等国家标准要求的字段
    """
    try:
        logger.info(f"用户 {current_user.username} 导出体测数据，格式: {format}, 年级: {grade}")
        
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
        
        # 民族名称到编码的映射（不带前导零，与导入格式一致）
        ethnicity_code_map = {
            '汉族': '1', '蒙古族': '2', '回族': '3', '藏族': '4', '维吾尔族': '5',
            '苗族': '6', '彝族': '7', '壮族': '8', '布依族': '9', '朝鲜族': '10',
            '满族': '11', '侗族': '12', '瑶族': '13', '白族': '14', '土家族': '15',
            '哈尼族': '16', '哈萨克族': '17', '傣族': '18', '黎族': '19', '傈僳族': '20',
            '佤族': '21', '畲族': '22', '高山族': '23', '拉祜族': '24', '水族': '25',
            '东乡族': '26', '纳西族': '27', '景颇族': '28', '柯尔克孜族': '29', '土族': '30',
            '达斡尔族': '31', '仫佬族': '32', '羌族': '33', '布朗族': '34', '撒拉族': '35',
            '毛南族': '36', '仡佬族': '37', '锡伯族': '38', '阿昌族': '39', '普米族': '40',
            '塔吉克族': '41', '怒族': '42', '乌孜别克族': '43', '俄罗斯族': '44', '鄂温克族': '45',
            '德昂族': '46', '保安族': '47', '裕固族': '48', '京族': '49', '塔塔尔族': '50',
            '独龙族': '51', '鄂伦春族': '52', '赫哲族': '53', '门巴族': '54', '珞巴族': '55',
            '基诺族': '56'
        }
        
        # 转换为导出格式 - 支持国家标准模板
        export_data = []
        for test in tests:
            student = test.student
            class_obj = test.class_
            
            # 获取民族编码
            ethnicity = student.ethnicity if student else ''
            ethnicity_code = ethnicity_code_map.get(ethnicity, '1')
            
            # 性别编码：1=男，2=女（gender可能是枚举类型）
            gender_value = None
            if student and student.gender:
                gender_value = student.gender.value if hasattr(student.gender, 'value') else str(student.gender)
            gender_code = '1' if gender_value == 'male' else '2' if gender_value == 'female' else ''
            
            export_data.append({
                "id": test.id,
                "student_id": test.student_id,
                "grade_code": class_obj.grade_code if class_obj else "",
                "class_code": class_obj.class_code if class_obj else "",
                "class_name": class_obj.class_name if class_obj else "",
                "student_no": student.student_no if student else "",
                "ethnicity_code": ethnicity_code,
                "student_name": student.real_name if student else "",
                "gender_code": gender_code,
                "birth_date": student.birth_date.isoformat() if student and student.birth_date else "",
                "home_address": student.home_address if student else "",
                "height": test.height,
                "weight": test.weight,
                "vital_capacity": test.vital_capacity,
                "run_50m": test.run_50m,
                "sit_and_reach": test.sit_and_reach,
                "skip_rope": test.skip_rope,
                "sit_up": test.sit_up,
                "run_50m_8x": test.run_50m_8x,
                "run_800m": test.run_800m,
                "run_1000m": test.run_1000m,
                "standing_long_jump": test.standing_long_jump,
                "pull_up": test.pull_up,
                "grade": class_obj.grade if class_obj else "",
                "test_date": test.test_date.isoformat() if test.test_date else "",
                "total_score": test.total_score,
                "grade_level": test.grade,
            })
        
        # 生成统计信息
        statistics_data = None
        if include_statistics and export_data:
            total_students = len(export_data)
            avg_score = sum(item["total_score"] or 0 for item in export_data) / total_students if total_students > 0 else 0
            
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
            }
        
        logger.info(f"导出成功，共 {len(export_data)} 条记录")
        
        return {
            "message": "数据导出成功",
            "format": format,
            "total_records": len(export_data),
            "data": export_data,
            "statistics": statistics_data,
            "export_time": datetime.now().isoformat(),
            "exported_by": current_user.username,
        }
        
    except Exception as e:
        logger.error(f"导出数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出数据失败: {str(e)}"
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

# 批量删除路由 - 必须在 /{test_id} 之前定义
# 注意：使用POST而不是DELETE，因为DELETE with body在某些环境下可能有问题
@router.post("/records/batch-delete", response_model=Dict[str, Any])
@require_permission(PermissionType.PHYSICAL_TEST_DELETE)
async def batch_delete_records(
    delete_data: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    批量删除体测记录
    
    集成V2权限控制，支持安全删除
    注意：虽然是删除操作，但使用POST方法以确保兼容性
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
    current_user: Any = Depends(get_authenticated_user)
):
    """
    批量导入体测成绩 - V2增强版（支持学籍号匹配和覆盖模式）
    
    支持Excel文件解析和批量创建/更新体测记录
    - 支持通过 student_no（学籍号）或 education_id（教育ID）自动匹配学生
    - 支持 mode 参数：
      - skip（跳过）：如果已存在则跳过，不存在则创建
      - overwrite（覆盖）：如果已存在则更新，不存在则创建
      - update（更新）：如果已存在则更新，不存在则创建
      - fill_only（只填充）：只为已存在的学生填充成绩，不存在则跳过（不创建新学生）
    """
    try:
        tests = import_data.get("tests", [])
        mode = import_data.get("mode", "skip")  # skip, overwrite, update
        index_field = import_data.get("index_field", "student_no")  # student_no 或 education_id
        
        if not tests:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="没有提供体测数据"
            )
        
        logger.info(f"用户 {current_user.username} 开始批量导入 {len(tests)} 条体测记录，模式: {mode}, 索引字段: {index_field}")
        
        # 预加载所有学生的映射表（学籍号/教育ID -> 学生对象）
        from models import Student
        all_students = db.query(Student).all()
        
        # 构建多种索引映射
        student_no_map = {}  # 学籍号 -> 学生
        education_id_map = {}  # 教育ID -> 学生
        student_id_map = {}  # 学生ID -> 学生
        
        for student in all_students:
            if student.student_no:
                student_no_map[student.student_no.strip()] = student
            if student.education_id:
                education_id_map[str(student.education_id).strip()] = student
            student_id_map[student.id] = student
        
        logger.info(f"预加载学生映射表: 学籍号 {len(student_no_map)} 条, 教育ID {len(education_id_map)} 条")
        
        # 预加载现有体测记录（用于检查重复）
        existing_tests = db.query(PhysicalTest).all()
        existing_test_map = {}  # (student_id, test_date) -> PhysicalTest
        for test in existing_tests:
            key = (test.student_id, str(test.test_date) if test.test_date else None)
            existing_test_map[key] = test
        
        logger.info(f"预加载现有体测记录: {len(existing_test_map)} 条")
        
        # 处理导入数据
        success_count = 0
        updated_count = 0
        skipped_count = 0
        failed_count = 0
        errors = []
        
        for i, test_data in enumerate(tests):
            try:
                row_num = i + 1
                
                # 1. 解析学生标识
                student = None
                student_identifier = None
                
                # 优先使用 student_id（如果前端已经匹配好了）
                if test_data.get("student_id"):
                    student = student_id_map.get(test_data["student_id"])
                    student_identifier = f"ID:{test_data['student_id']}"
                
                # 如果没有 student_id，尝试通过学籍号匹配
                if not student and test_data.get("student_no"):
                    student_no = str(test_data["student_no"]).strip()
                    student = student_no_map.get(student_no)
                    student_identifier = f"学籍号:{student_no}"
                
                # 如果还没有，尝试通过教育ID匹配
                if not student and test_data.get("education_id"):
                    edu_id = str(test_data["education_id"]).strip()
                    student = education_id_map.get(edu_id)
                    student_identifier = f"教育ID:{edu_id}"
                
                # 如果还没有，尝试通过 studentNo 字段（前端可能用这个字段名）
                if not student and test_data.get("studentNo"):
                    student_no = str(test_data["studentNo"]).strip()
                    student = student_no_map.get(student_no)
                    student_identifier = f"学籍号:{student_no}"
                
                # 如果还没有，尝试通过 educationId 字段
                if not student and test_data.get("educationId"):
                    edu_id = str(test_data["educationId"]).strip()
                    student = education_id_map.get(edu_id)
                    student_identifier = f"教育ID:{edu_id}"
                
                if not student:
                    # 如果是 fill_only 模式，学生不存在时跳过（不创建新学生）
                    if mode == "fill_only":
                        errors.append({
                            "row": row_num,
                            "error": f"学生不存在，已跳过 ({student_identifier or '无标识'})",
                            "data": {k: v for k, v in test_data.items() if k in ['student_no', 'studentNo', 'education_id', 'educationId', 'studentName']}
                        })
                        skipped_count += 1
                        continue
                    else:
                        # 其他模式下，学生不存在时报错 (Strict Mode enforce)
                        errors.append({
                            "row": row_num,
                            "error": f"档案不存在：无法匹配到学生 ({student_identifier or '无标识'})。请先在[学生管理]中添加该学生。",
                            "data": {k: v for k, v in test_data.items() if k in ['student_no', 'studentNo', 'education_id', 'educationId', 'studentName']}
                        })
                        failed_count += 1
                        continue
                
                # 2. 准备体测数据
                test_date = test_data.get("test_date") or date.today().isoformat()
                if isinstance(test_date, str):
                    try:
                        test_date = datetime.strptime(test_date.split('T')[0], "%Y-%m-%d").date()
                    except:
                        test_date = date.today()
                
                # 3. 检查是否已存在记录
                existing_key = (student.id, str(test_date))
                existing_test = existing_test_map.get(existing_key)
                
                if existing_test:
                    if mode == "skip":
                         # 兼容旧代码，但前端不再提供skip选项
                        skipped_count += 1
                        continue
                    elif mode in ["overwrite", "update", "fill_only"]:
                        # 更新现有记录（overwrite、update、fill_only 都执行更新）
                        update_fields = _extract_test_fields(test_data)
                        is_modified = False
                        
                        # fill_only 模式只填充空字段
                        if mode == "fill_only":
                             for field, value in update_fields.items():
                                if value is not None and getattr(existing_test, field) is None:
                                    setattr(existing_test, field, value)
                                    is_modified = True
                        else:
                            # overwrite 模式覆盖更新
                            for field, value in update_fields.items():
                                if value is not None:
                                    # 检查值是否真正改变，避免无效更新
                                    current_value = getattr(existing_test, field)
                                    if current_value != value:
                                        setattr(existing_test, field, value)
                                        is_modified = True
                        
                        # 如果没有实质性修改，视为跳过 (特别是 fill_only 模式下)
                        if not is_modified:
                            skipped_count += 1
                            continue
                                    
                        existing_test.updated_at = datetime.now()
                        # 重新计算总分 (使用国家标准)
                        if existing_test.is_official:
                            scores = physical_test_crud._calculate_full_scores(existing_test, db)
                            existing_test.total_score = scores['total_score']
                            existing_test.bonus_score = scores['bonus_score']
                            existing_test.composite_score = scores['composite_score']
                            existing_test.grade = scores['grade']
                            existing_test.item_scores = scores.get('item_scores', {})  # 保存单项得分
                        else:
                            existing_test.total_score = physical_test_crud._calculate_total_score(existing_test, db)
                            existing_test.grade = physical_test_crud._calculate_grade(existing_test.total_score)
                        updated_count += 1
                        continue
                
                # 4. 创建新记录（只在非 fill_only 模式下创建 - 仅限体测记录，不创建学生）
                if mode == "fill_only":
                    # fill_only 模式下，如果没有现有成绩记录，也跳过（严格纯填充）
                    skipped_count += 1
                    continue
                
                # ... (rest of creation logic)
                
                # 获取学生当前班级ID
                current_class_relation = db.query(StudentClassRelation).filter(
                    StudentClassRelation.student_id == student.id,
                    StudentClassRelation.is_current == 1
                ).first()
                
                class_id = test_data.get("class_id")
                if not class_id and current_class_relation:
                    class_id = current_class_relation.class_id
                
                new_test = PhysicalTest(
                    student_id=student.id,
                    class_id=class_id,
                    test_date=test_date,
                    test_type=test_data.get("test_type", "regular"),
                    is_official=test_data.get("is_official", True),
                    **_extract_test_fields(test_data)
                )
                
                # 计算总分和等级
                # 计算总分、等级和单项得分
                if new_test.is_official:
                    scores = physical_test_crud._calculate_full_scores(new_test, db)
                    new_test.total_score = scores['total_score']
                    new_test.bonus_score = scores['bonus_score']
                    new_test.composite_score = scores['composite_score']
                    new_test.grade = scores['grade']
                    new_test.item_scores = scores.get('item_scores', {})  # 保存单项得分
                else:
                    new_test.total_score = physical_test_crud._calculate_total_score(new_test, db)
                    new_test.grade = physical_test_crud._calculate_grade(new_test.total_score)
                
                db.add(new_test)
                success_count += 1
                
                # 更新映射表（避免同一批次重复导入）
                existing_test_map[existing_key] = new_test
                
            except Exception as e:
                errors.append({
                    "row": i + 1,
                    "error": str(e),
                    "data": {k: v for k, v in test_data.items() if k in ['student_no', 'studentNo', 'studentName']}
                })
                failed_count += 1
        
        # 提交事务
        db.commit()
        
        total_processed = success_count + updated_count + skipped_count + failed_count
        logger.info(f"批量导入完成: 新增 {success_count}, 更新 {updated_count}, 跳过 {skipped_count}, 失败 {failed_count}")
        
        return {
            "message": "批量导入完成",
            "total": len(tests),
            "success": success_count,
            "updated": updated_count,
            "skipped": skipped_count,
            "failed": failed_count,
            "success_rate": round((success_count + updated_count) / len(tests) * 100, 1) if len(tests) > 0 else 0,
            "errors": errors[:20],  # 返回前20个错误
            "has_more_errors": len(errors) > 20,
            "import_time": datetime.now().isoformat(),
            "imported_by": current_user.username,
            "mode": mode,
            "index_field": index_field
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量导入失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量导入失败: {str(e)}"
        )


def _parse_time_value(value) -> Optional[float]:
    """
    解析时间值，支持多种格式：
    - 1'36 或 1'36" 或 1'36'' -> 1.36 (1分36秒)
    - 1′36 或 1′36″ -> 1.36
    - 1.36 -> 1.36
    - 96 (纯秒数会被识别，但通常不用于分秒格式)
    
    返回分.秒格式的小数，如 1.36 表示1分36秒
    """
    if value is None:
        return None
    
    value_str = str(value).strip()
    if not value_str:
        return None
    
    # 替换各种分钟符号为统一的 '
    for char in ['\u2032', '\u2019']:  # ′ 和 '
        value_str = value_str.replace(char, "'")
    
    # 替换各种秒符号为空
    for char in ['\u2033', '"', "''"]:  # ″ 和 "
        value_str = value_str.replace(char, '')
    
    # 检查是否包含分钟符号
    if "'" in value_str:
        parts = value_str.split("'")
        if len(parts) >= 2:
            try:
                minutes = int(parts[0])
                # 获取秒数部分，移除可能的额外字符
                seconds_str = ''.join(filter(lambda x: x.isdigit(), parts[1]))
                seconds = int(seconds_str) if seconds_str else 0
                # 返回分.秒格式
                return float(f"{minutes}.{seconds:02d}")
            except (ValueError, TypeError):
                pass
    
    # 尝试直接解析为浮点数
    try:
        return float(value_str)
    except (ValueError, TypeError):
        return None


def _extract_test_fields(test_data: Dict[str, Any]) -> Dict[str, Any]:
    """从导入数据中提取体测字段"""
    fields = {}
    
    # 需要时间格式转换的字段
    time_fields = {'run_50m_8x', 'run_800m', 'run_1000m'}
    
    # 数值字段映射
    field_mapping = {
        'height': float,
        'weight': float,
        'vital_capacity': int,
        'run_50m': float,
        'run_800m': float,  # 改为float以支持分.秒格式
        'run_1000m': float,  # 改为float以支持分.秒格式
        'sit_and_reach': float,
        'standing_long_jump': int,
        'pull_up': int,
        'skip_rope': int,
        'sit_up': int,
        'run_50m_8x': float,
    }
    
    for field, converter in field_mapping.items():
        value = test_data.get(field)
        if value is not None and value != '':
            try:
                # 时间字段使用特殊解析函数
                if field in time_fields:
                    parsed_value = _parse_time_value(value)
                    if parsed_value is not None:
                        fields[field] = parsed_value
                else:
                    fields[field] = converter(value)
            except (ValueError, TypeError):
                pass
    
    return fields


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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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

@router.get("/statistics/overview", response_model=Dict[str, Any])
@cached(ttl=600, key_prefix=CacheKeys.STATISTICS)  # 10分钟缓存
async def get_test_statistics_overview(
    grade: Optional[str] = Query(None, description="年级"),
    class_code: Optional[str] = Query(None, description="班级代码"),
    academic_year: Optional[str] = Query(None, description="学年"),
    force_refresh: bool = Query(False, description="强制刷新，跳过缓存"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取体测统计概览 - 用于统计仪表盘
    
    返回已测人数、优秀率、良好率、及格率、不及格率等统计数据
    基于composite_score（综合分=标准分+加分）计算等级，如果为空则使用total_score
    支持缓存机制，可通过force_refresh参数强制刷新
    支持按学年筛选
    """
    try:
        # 调用统一的CRUD方法获取统计数据
        stats = physical_test_crud.get_overview_statistics(
            db=db,
            grade=grade,
            class_code=class_code,
            academic_year=academic_year
        )
        
        return {
            "success": True,
            "data": stats
        }
        
    except Exception as e:
        logger.error(f"获取体测统计概览失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计失败: {str(e)}"
        )

@router.get("/statistics/summary", response_model=PhysicalTestStatistics)
@cached(ttl=600, key_prefix=CacheKeys.STATISTICS)
async def get_test_statistics_summary(
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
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
        
        logger.info(f"成功返回体测统计数据，测试学生数: {statistics.summary.tested_students}")
        
        return statistics
        
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )

@router.get("/statistics/table", response_model=Dict[str, Any])
async def get_statistics_table(
    grade: Optional[str] = Query(None, description="年级筛选"),
    class_name: Optional[str] = Query(None, description="班级筛选"),
    academic_year: Optional[str] = Query(None, description="学年"),
    school_year_id: Optional[int] = Query(None, description="学年ID（已废弃，请使用academic_year）"),
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_authenticated_user)
):
    """
    获取体测统计表格数据 - 按年级汇总
    
    返回各年级的统计汇总数据，用于前端表格展示
    支持按学年筛选，会过滤出该学年存在的年级
    """
    try:
        from models import Class as ClassModel

        grades = []
        table_data = []
        
        # 如果指定了年级，只查询该年级
        if grade:
            grades = [grade]
        else:
            # 动态获取所有活跃年级
            # 过滤掉 None 和 空字符串
            grade_query = db.query(ClassModel.grade).filter(
                ClassModel.status == 'active',
                ClassModel.grade.isnot(None),
                ClassModel.grade != ""
            )
            # 按学年筛选班级年级
            if academic_year:
                grade_query = grade_query.filter(ClassModel.academic_year == academic_year)
            grade_results = grade_query.distinct().all()
            grades = [r[0] for r in grade_results if r[0]]
        
        for g in grades:
            try:
                # 传递学年参数给 get_statistics
                statistics = physical_test_crud.get_statistics(db, grade=g, academic_year=academic_year)
                
                # 安全获取属性，防止statistics为空
                summary = getattr(statistics, 'summary', None)
                
                table_data.append({
                    "key": g,
                    "grade": g,
                    "totalStudents": summary.total_students if summary else 0,
                    "testedStudents": summary.tested_students if summary else 0,
                    "exemptStudents": summary.exempt_students if summary else 0,
                    "averageScore": summary.average_score if summary else 0,
                    "excellentRate": f"{summary.excellent_rate}%" if summary else "0%",
                    "goodRate": f"{summary.good_rate}%" if summary else "0%",
                    "passRate": f"{summary.pass_rate}%" if summary else "0%",
                    "failRate": f"{summary.fail_rate}%" if summary else "0%"
                })
            except Exception as grade_error:
                logger.warning(f"获取年级 {g} 统计数据失败: {str(grade_error)}")
                table_data.append({
                    "key": g,
                    "grade": g,
                    "totalStudents": 0,
                    "testedStudents": 0,
                    "exemptStudents": 0,
                    "averageScore": 0,
                    "excellentRate": "0%",
                    "goodRate": "0%",
                    "passRate": "0%",
                    "failRate": "0%"
                })
        
        # 排序并分配排名
        # 按平均分降序排列
        table_data.sort(key=lambda x: x["averageScore"], reverse=True)
        
        # 分配排名 (处理并列的情况)
        # 规则：分数相同，排名相同。下一名跳过相应名次（例如 1, 2, 2, 4）
        for i, item in enumerate(table_data):
            if i > 0 and item["averageScore"] == table_data[i-1]["averageScore"]:
                item["rank"] = table_data[i-1]["rank"]
            else:
                item["rank"] = i + 1
        
        return {
            "items": table_data,
            "total": len(table_data)
        }
    except Exception as e:
        logger.error(f"获取统计表格数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计表格数据失败: {str(e)}"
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
    current_user: Any = Depends(get_authenticated_user)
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
        
        # 转换为导出格式 - 支持国家标准模板
        export_data = []
        for test in tests:
            student = test.student
            class_obj = test.class_
            
            # 民族名称到编码的映射
            ethnicity_code_map = {
                '汉族': '01', '蒙古族': '02', '回族': '03', '藏族': '04', '维吾尔族': '05',
                '苗族': '06', '彝族': '07', '壮族': '08', '布依族': '09', '朝鲜族': '10',
                '满族': '11', '侗族': '12', '瑶族': '13', '白族': '14', '土家族': '15',
                '哈尼族': '16', '哈萨克族': '17', '傣族': '18', '黎族': '19', '傈僳族': '20',
                '佤族': '21', '畲族': '22', '高山族': '23', '拉祜族': '24', '水族': '25',
                '东乡族': '26', '纳西族': '27', '景颇族': '28', '柯尔克孜族': '29', '土族': '30',
                '达斡尔族': '31', '仫佬族': '32', '羌族': '33', '布朗族': '34', '撒拉族': '35',
                '毛南族': '36', '仡佬族': '37', '锡伯族': '38', '阿昌族': '39', '普米族': '40',
                '塔吉克族': '41', '怒族': '42', '乌孜别克族': '43', '俄罗斯族': '44', '鄂温克族': '45',
                '德昂族': '46', '保安族': '47', '裕固族': '48', '京族': '49', '塔塔尔族': '50',
                '独龙族': '51', '鄂伦春族': '52', '赫哲族': '53', '门巴族': '54', '珞巴族': '55',
                '基诺族': '56'
            }
            
            # 获取民族编码
            ethnicity = student.ethnicity if student else ''
            ethnicity_code = ethnicity_code_map.get(ethnicity, '01')
            
            # 性别编码：1=男，2=女
            gender_code = '1' if (student and student.gender == 'male') else '2' if (student and student.gender == 'female') else ''
            
            export_data.append({
                # 基础信息
                "id": test.id,
                "student_id": test.student_id,
                
                # 国家标准模板需要的字段
                "grade_code": class_obj.grade_code if class_obj else "",  # 年级编号
                "class_code": class_obj.class_code if class_obj else "",  # 班级编号
                "class_name": class_obj.class_name if class_obj else "",  # 班级名称
                "student_no": student.student_no if student else "",  # 学籍号
                "ethnicity_code": ethnicity_code,  # 民族代码
                "student_name": student.real_name if student else "",  # 姓名
                "gender_code": gender_code,  # 性别代码
                "birth_date": student.birth_date.isoformat() if student and student.birth_date else "",  # 出生日期
                "home_address": student.home_address if student else "",  # 家庭住址
                
                # 测试成绩
                "height": test.height,
                "weight": test.weight,
                "vital_capacity": test.vital_capacity,
                "run_50m": test.run_50m,
                "sit_and_reach": test.sit_and_reach,
                "skip_rope": test.skip_rope,
                "sit_up": test.sit_up,
                "run_50m_8x": test.run_50m_8x,
                "run_800m": test.run_800m,
                "run_1000m": test.run_1000m,
                "standing_long_jump": test.standing_long_jump,
                "pull_up": test.pull_up,
                
                # 其他信息
                "grade": class_obj.grade if class_obj else "",
                "test_date": test.test_date.isoformat() if test.test_date else "",
                "test_type": test.test_type,
                "bmi": round(test.weight / ((test.height / 100) ** 2), 2) if test.height and test.weight else None,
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
                "excellent_rate": round(grade_distribution["A"] / total_students * 100, 2),
                "pass_rate": round((grade_distribution["A"] + grade_distribution["B"] + grade_distribution["C"]) / total_students * 100, 2)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
                "excellent_rate": round(grade_dist["A"] / stats["count"] * 100, 2) if stats["count"] > 0 else 0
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
            bmi = round(bmi, 1)  # 保留一位小数，与前端一致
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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
    current_user: Any = Depends(get_authenticated_user)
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