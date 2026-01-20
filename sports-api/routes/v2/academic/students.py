# 体育教学辅助网站 - 学生管理API路由 v2
# 学生档案管理相关接口

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
from datetime import date
from database import get_db
from crud import student_crud, class_crud
from schemas import (
    StudentCreate, StudentUpdate, StudentResponse, StudentDetailResponse,
    StudentListResponse, StudentQueryParams, BaseResponse, ErrorResponse
)
from models import GenderEnum, StatusEnum, SportsLevelEnum, StudentClassRelation, Class
from auth import get_current_user_from_token
from task_manager import task_manager, ImportStage, run_async_task
import models

# 依赖: 获取当前用户
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    return get_current_user_from_token(credentials, db)

def require_admin(current_user = Depends(get_current_user)):
    """要求管理员权限"""
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user

def enhance_student_response(db: Session, student, academic_year: str = None):
    """增强学生响应, 添加班级信息和字段映射
    
    Args:
        db: 数据库会话
        student: 学生对象
        academic_year: 可选的学年参数，如果提供则查询指定学年的班级信息
                      如果不提供则查询当前班级（is_current=1）
    """
    # 获取学生的班级关联
    if academic_year:
        # 查询指定学年的班级关联
        current_relation = db.query(StudentClassRelation).join(Class).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.academic_year == academic_year
        ).first()
    else:
        # 查询当前班级关联
        current_relation = db.query(StudentClassRelation).join(Class).filter(
            StudentClassRelation.student_id == student.id,
            StudentClassRelation.is_current == 1
        ).first()
    
    # 将枚举值转换为字符串的辅助函数
    def enum_to_str(value):
        if value is None:
            return None
        if hasattr(value, 'value'):
            return value.value
        return str(value)
    
    # 将日期转换为ISO格式字符串的辅助函数
    def date_to_str(value):
        if value is None:
            return None
        if hasattr(value, 'isoformat'):
            return value.isoformat()
        return str(value)
    
    # 构建基础学生数据 - 确保所有枚举值都转换为字符串
    student_dict = {
        "id": student.id,
        "student_no": student.student_no,
        "name": student.real_name,
        "real_name": student.real_name,
        "gender": enum_to_str(student.gender),
        "birth_date": date_to_str(student.birth_date),
        "ethnicity": student.ethnicity,
        "id_card": student.id_card,
        "education_id": student.education_id,
        "home_address": student.home_address,
        "health_status": student.health_status,
        "allergy_info": student.allergy_info,
        "special_notes": student.special_notes,
        "status": enum_to_str(student.status),
        "enrollment_date": date_to_str(student.enrollment_date),
        "graduation_date": date_to_str(student.graduation_date),
        "created_at": date_to_str(student.created_at),
        "updated_at": date_to_str(student.updated_at),
        
        # 添加班级信息
        "class_id": None,
        "grade_code": None,
        "class_code": None,
        "class_name": None,
        "grade": None,
        "academic_year": None,
        "origin": getattr(student, 'origin', None) or '未知'
    }
    
    if current_relation:
        class_obj = db.query(Class).filter(Class.id == current_relation.class_id).first()
        if class_obj:
            student_dict.update({
                "class_id": class_obj.id,
                "grade_code": class_obj.grade_code,
                "class_code": class_obj.class_code,
                "class_name": class_obj.class_name,
                "grade": class_obj.grade,
                "academic_year": current_relation.academic_year
            })
    
    return student_dict

# 创建路由器
router = APIRouter()

@router.get("", response_model=dict)
async def get_students(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=500, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    
    # 原有参数（保持向后兼容）
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    
    # 新增参数 - 支持前端直接传递的参数名
    grade_code: Optional[str] = Query(None, description="年级编号"),
    class_code: Optional[str] = Query(None, description="班级编号"),
    
    # 多选支持
    grade_codes: Optional[str] = Query(None, description="多个年级编号，逗号分隔"),
    class_codes: Optional[str] = Query(None, description="多个班级编号，逗号分隔"),
    
    # 学年筛选
    academic_year: Optional[str] = Query(None, description="学年，如2025-2026"),
    
    # 其他过滤参数
    gender: Optional[GenderEnum] = Query(None, description="性别"),
    status: Optional[StatusEnum] = Query(None, description="状态"),
    ethnicity: Optional[str] = Query(None, description="民族"),
    physical_test_status: Optional[str] = Query(None, description="体测状态: tested, untested"),
    db: Session = Depends(get_db)
):
    """获取学生列表"""
    try:
        query = db.query(models.Student)
        
        # 只有明确指定status参数时才进行状态过滤
        if status is not None:
            query = query.filter(models.Student.status == status.value)
        
        if search:
            query = query.filter(
                or_(
                    models.Student.real_name.contains(search),
                    models.Student.student_no.contains(search)
                )
            )
        
        if gender:
            query = query.filter(models.Student.gender == gender.value)
        
        if ethnicity:
            query = query.filter(models.Student.ethnicity == ethnicity)
        
        # 处理班级过滤 - 支持多种参数格式
        class_filter_applied = False
        
        # 1. 多个班级编号过滤（优先级最高）
        if class_codes:
            code_list = [code.strip() for code in class_codes.split(',') if code.strip()]
            if code_list:
                # 查询班级时考虑学年
                class_query = db.query(Class.id).filter(Class.class_code.in_(code_list))
                if academic_year:
                    class_query = class_query.filter(Class.academic_year == academic_year)
                class_ids_subquery = class_query.subquery()
                
                # 查询学生时根据学年筛选
                if academic_year:
                    student_ids = db.query(StudentClassRelation.student_id).filter(
                        StudentClassRelation.class_id.in_(class_ids_subquery),
                        StudentClassRelation.academic_year == academic_year
                    ).subquery()
                else:
                    student_ids = db.query(StudentClassRelation.student_id).filter(
                        StudentClassRelation.class_id.in_(class_ids_subquery),
                        StudentClassRelation.is_current == 1
                    ).subquery()
                query = query.filter(models.Student.id.in_(student_ids))
                class_filter_applied = True
        
        # 2. 单个班级编号过滤
        elif class_code and not class_filter_applied:
            # 查询班级时考虑学年
            class_query = db.query(Class).filter(Class.class_code == class_code)
            if academic_year:
                class_query = class_query.filter(Class.academic_year == academic_year)
            class_obj = class_query.first()
            
            if class_obj:
                if academic_year:
                    student_ids = db.query(StudentClassRelation.student_id).filter(
                        StudentClassRelation.class_id == class_obj.id,
                        StudentClassRelation.academic_year == academic_year
                    ).subquery()
                else:
                    student_ids = db.query(StudentClassRelation.student_id).filter(
                        StudentClassRelation.class_id == class_obj.id,
                        StudentClassRelation.is_current == 1
                    ).subquery()
                query = query.filter(models.Student.id.in_(student_ids))
                class_filter_applied = True
        
        # 3. 班级ID过滤（向后兼容）
        elif class_id and not class_filter_applied:
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id == class_id,
                StudentClassRelation.is_current == 1
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
            class_filter_applied = True
        
        # 处理年级过滤 - 支持多种参数格式
        grade_filter_applied = False
        
        # 1. 多个年级编号过滤（优先级最高）
        if grade_codes:
            code_list = [code.strip() for code in grade_codes.split(',') if code.strip()]
            if code_list:
                class_ids_subquery = db.query(Class.id).filter(Class.grade_code.in_(code_list)).subquery()
                student_ids = db.query(StudentClassRelation.student_id).filter(
                    StudentClassRelation.class_id.in_(class_ids_subquery),
                    StudentClassRelation.is_current == 1
                ).subquery()
                query = query.filter(models.Student.id.in_(student_ids))
                grade_filter_applied = True
        
        # 2. 单个年级编号过滤
        elif grade_code and not grade_filter_applied:
            class_ids_subquery = db.query(Class.id).filter(Class.grade_code == grade_code).subquery()
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id.in_(class_ids_subquery),
                StudentClassRelation.is_current == 1
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
            grade_filter_applied = True
        
        # 3. 年级名称过滤（向后兼容）
        elif grade and not grade_filter_applied:
            if grade.isdigit() and len(grade) == 2:
                class_ids_subquery = db.query(Class.id).filter(Class.grade_code == grade).subquery()
            else:
                class_ids_subquery = db.query(Class.id).filter(Class.grade == grade).subquery()
            
            # 筛选指定年级的学生
            # 如果指定了学年，按学年筛选；否则按当前关联筛选
            if academic_year:
                student_ids = db.query(StudentClassRelation.student_id).filter(
                    StudentClassRelation.class_id.in_(class_ids_subquery),
                    StudentClassRelation.academic_year == academic_year
                ).subquery()
            else:
                student_ids = db.query(StudentClassRelation.student_id).filter(
                    StudentClassRelation.class_id.in_(class_ids_subquery),
                    StudentClassRelation.is_current == 1
                ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
        
        # 学年筛选 - 根据学生-班级关联的学年过滤
        # 注意：不能要求is_current=1，否则无法查询历史学年数据（旧学年的is_current=0）
        if academic_year:
            student_ids_by_year = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.academic_year == academic_year
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids_by_year))
        
        if physical_test_status:
            # 获取有体测记录的学生ID
            # 获取当前年份
            current_year = date.today().year
            # 如果当前是下半年(9月后)，则是当前年份；上半年则是去年
            if date.today().month < 9:
                academic_year_start = date(current_year - 1, 9, 1)
            else:
                academic_year_start = date(current_year, 9, 1)
                
            test_student_ids = db.query(models.PhysicalTest.student_id).filter(
                models.PhysicalTest.test_date >= academic_year_start
            ).distinct().subquery()
            
            if physical_test_status == 'untested':
                # 筛选未测学生(ID不在体测表中的)
                query = query.filter(models.Student.id.notin_(test_student_ids))
            elif physical_test_status == 'tested':
                # 筛选已测学生
                query = query.filter(models.Student.id.in_(test_student_ids))

        total = query.count()
        students = query.offset((page - 1) * page_size).limit(page_size).all()
        
        enhanced_students = []
        for student in students:
            enhanced_student = enhance_student_response(db, student, academic_year)
            enhanced_students.append(enhanced_student)
        
        total_pages = (total + page_size - 1) // page_size
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "items": enhanced_students
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取学生列表失败: {str(e)}")

@router.get("/statistics", response_model=dict)
async def get_student_statistics(
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db)
):
    """获取学生统计信息"""
    try:
        # 年级统计 - 根据学年筛选
        grade_stats_query = db.query(
            Class.grade_code,
            Class.grade,
            func.count(StudentClassRelation.student_id).label('count')
        ).join(
            StudentClassRelation, Class.id == StudentClassRelation.class_id
        )
        
        # 根据学年筛选
        if academic_year:
            grade_stats_query = grade_stats_query.filter(
                StudentClassRelation.academic_year == academic_year
            )
        else:
            grade_stats_query = grade_stats_query.filter(
                StudentClassRelation.is_current == 1
            )
        
        grade_stats = grade_stats_query.group_by(
            Class.grade_code, Class.grade
        ).all()
        
        # 计算总学生数（基于筛选后的年级统计）
        total_students = sum(count for _, _, count in grade_stats)
        
        # 班级统计 - 根据学年筛选
        class_stats_query = db.query(
            Class.class_code,
            Class.class_name,
            Class.grade_code,
            func.count(StudentClassRelation.student_id).label('count')
        ).join(
            StudentClassRelation, Class.id == StudentClassRelation.class_id
        )
        
        if academic_year:
            class_stats_query = class_stats_query.filter(
                StudentClassRelation.academic_year == academic_year
            )
        else:
            class_stats_query = class_stats_query.filter(
                StudentClassRelation.is_current == 1
            )
        
        class_stats = class_stats_query.group_by(
            Class.id, Class.class_code, Class.class_name, Class.grade_code
        ).all()
        
        # 性别统计
        gender_stats = db.query(
            models.Student.gender,
            func.count(models.Student.id).label('count')
        ).group_by(models.Student.gender).all()
        
        # 民族统计
        ethnicity_stats = db.query(
            models.Student.ethnicity,
            func.count(models.Student.id).label('count')
        ).group_by(models.Student.ethnicity).order_by(
            func.count(models.Student.id).desc()
        ).all()
        
        # 状态统计
        status_stats = db.query(
            models.Student.status,
            func.count(models.Student.id).label('count')
        ).group_by(models.Student.status).all()
        
        # 未分配班级的学生统计
        unassigned_query = db.query(models.Student).outerjoin(
            StudentClassRelation,
            (models.Student.id == StudentClassRelation.student_id)
        )
        if academic_year:
            unassigned_query = unassigned_query.filter(
                or_(
                    StudentClassRelation.student_id.is_(None),
                    StudentClassRelation.academic_year != academic_year
                )
            )
        else:
            unassigned_query = unassigned_query.filter(
                or_(
                    StudentClassRelation.student_id.is_(None),
                    StudentClassRelation.is_current != 1
                )
            )
        unassigned_students = 0  # 简化：暂不计算未分配学生
        
        # 格式化返回数据 - 确保所有键都是字符串类型
        statistics = {
            "total": total_students,
            "gradeStats": {
                str(grade_code): {
                    "name": grade_name,
                    "count": count
                }
                for grade_code, grade_name, count in grade_stats
            },
            "classStats": {
                str(class_code): {
                    "name": class_name,
                    "grade_code": str(grade_code) if grade_code else None,
                    "count": count
                }
                for class_code, class_name, grade_code, count in class_stats if class_code
            },
            "genderStats": {
                # 将枚举值转换为字符串
                (gender.value if hasattr(gender, 'value') else str(gender)): count 
                for gender, count in gender_stats if gender
            },
            "ethnicityStats": {
                str(ethnicity): count 
                for ethnicity, count in ethnicity_stats if ethnicity
            },
            "statusStats": {
                # 将枚举值转换为字符串
                (status.value if hasattr(status, 'value') else str(status)): count 
                for status, count in status_stats if status
            },
            "unassignedCount": unassigned_students
        }
        
        return {
            "success": True,
            "data": statistics,
            "message": "获取学生统计信息成功"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取学生统计信息失败: {str(e)}")

# 导出接口 - 必须在 /{student_id} 之前定义
@router.get("/export", response_model=dict)
async def export_students(
    format: str = Query("excel", description="导出格式"),
    grade: Optional[str] = Query(None, description="年级过滤"),
    class_code: Optional[str] = Query(None, description="班级编号过滤"),
    db: Session = Depends(get_db)
):
    """导出学生数据"""
    try:
        import logging
        logger = logging.getLogger(__name__)
        
        # 构建查询 - 获取所有学生
        query = db.query(models.Student)
        
        # 应用过滤条件（只有在明确指定了过滤条件时才过滤）
        if grade or class_code:
            class_ids_subquery = db.query(Class.id)
            if grade:
                class_ids_subquery = class_ids_subquery.filter(Class.grade == grade)
            if class_code:
                class_ids_subquery = class_ids_subquery.filter(Class.class_code == class_code)
            class_ids_subquery = class_ids_subquery.subquery()
            
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id.in_(class_ids_subquery),
                StudentClassRelation.is_current == 1
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
        
        students = query.all()
        logger.info(f"导出学生数据：共找到 {len(students)} 名学生")
        
        # 民族名称到编码的映射（不带前导零）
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
        
        # 转换为导出格式
        export_data = []
        for student in students:
            # 获取学生的班级信息
            current_relation = db.query(StudentClassRelation).join(Class).filter(
                StudentClassRelation.student_id == student.id,
                StudentClassRelation.is_current == 1
            ).first()
            
            class_obj = None
            if current_relation:
                class_obj = db.query(Class).filter(Class.id == current_relation.class_id).first()
            
            # 获取民族编码
            ethnicity = student.ethnicity if student.ethnicity else ''
            ethnicity_code = ethnicity_code_map.get(ethnicity, '1')
            
            # 获取性别编码
            gender_value = None
            if student.gender:
                gender_value = student.gender.value if hasattr(student.gender, 'value') else str(student.gender)
            gender_code = '1' if gender_value == 'male' else '2' if gender_value == 'female' else ''
            
            export_data.append({
                "grade_code": class_obj.grade_code if class_obj else "",
                "class_code": class_obj.class_code if class_obj else "",
                "class_name": class_obj.class_name if class_obj else "",
                "student_no": student.student_no or "",
                "ethnicity_code": ethnicity_code,
                "student_name": student.real_name or "",
                "gender_code": gender_code,
                "birth_date": student.birth_date.isoformat() if student.birth_date else "",
                "home_address": student.home_address or "",
                "education_id": student.education_id or "",
                "id_card": student.id_card or "",
            })
        
        return {
            "success": True,
            "message": "数据导出成功",
            "total_records": len(export_data),
            "data": export_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出学生数据失败: {str(e)}")


@router.get("/{student_id}", response_model=dict)
async def get_student(student_id: int, db: Session = Depends(get_db)):
    """获取学生详细信息"""
    try:
        student = student_crud.get_student(db, student_id)
        if not student:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        enhanced_student = enhance_student_response(db, student)
        return enhanced_student
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取学生信息失败: {str(e)}")

@router.post("/", response_model=StudentResponse, status_code=201)
async def create_student(student_data: StudentCreate, db: Session = Depends(get_db)):
    """创建新学生"""
    try:
        if student_data.student_no:
            existing_student = db.query(models.Student).filter(
                models.Student.student_no == student_data.student_no
            ).first()
            if existing_student:
                raise HTTPException(status_code=400, detail="学籍号已存在")
        
        new_student = student_crud.create_student(db, student_data)
        return StudentResponse.model_validate(new_student)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建学生失败: {str(e)}")

@router.put("/{student_id}", response_model=StudentResponse)
async def update_student(student_id: int, student_data: StudentUpdate, db: Session = Depends(get_db)):
    """更新学生信息"""
    try:
        existing_student = student_crud.get_student(db, student_id)
        if not existing_student:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        updated_student = student_crud.update_student(db, student_id, student_data)
        return StudentResponse.model_validate(updated_student)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新学生信息失败: {str(e)}")

@router.delete("/{student_id}", response_model=BaseResponse)
async def delete_student(student_id: int, db: Session = Depends(get_db)):
    """删除学生"""
    try:
        existing_student = student_crud.get_student(db, student_id)
        if not existing_student:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        success = student_crud.delete_student(db, student_id)
        if not success:
            raise HTTPException(status_code=500, detail="删除学生失败")
        
        return BaseResponse(message="学生删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除学生失败: {str(e)}")

@router.delete("/", response_model=BaseResponse)
async def delete_all_students(
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """清空所有学生（软删除）- 增强版"""
    try:
        print("🧹 开始软删除所有学生...")
        
        # 1. 验证用户权限
        if not current_user:
            raise HTTPException(status_code=401, detail="用户未认证")
        
        role_value = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
        if role_value != "admin":
            raise HTTPException(status_code=403, detail=f"需要管理员权限，当前角色: {role_value}")
        
        print(f"✅ 权限验证通过，用户: {getattr(current_user, 'username', 'unknown')}")
        
        # 2. 获取当前活跃学生数量
        active_count = db.query(models.Student).filter(
            models.Student.status == StatusEnum.active
        ).count()
        
        total_count = db.query(models.Student).count()
        
        print(f"📊 当前状态: 活跃学生 {active_count}, 总学生 {total_count}")
        
        if active_count == 0:
            return BaseResponse(message="没有需要清空的活跃学生")
        
        # 3. 执行软删除
        updated_count = db.query(models.Student).filter(
            models.Student.status == StatusEnum.active
        ).update(
            {"status": StatusEnum.inactive},
            synchronize_session=False
        )
        
        db.commit()
        
        print(f"✅ 软删除完成: {updated_count} 个学生状态更新为inactive")
        
        return BaseResponse(message=f"成功清空 {updated_count} 个学生信息（软删除）")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ 软删除失败: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"清空学生失败: {str(e)}")

@router.delete("/all/permanent", response_model=BaseResponse)
async def permanently_delete_all_students(
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """永久删除所有学生（物理删除）- 增强版"""
    import time
    from sqlalchemy import text
    
    start_time = time.time()
    
    try:
        print("🗑️  开始永久删除所有学生数据...")
        
        # 1. 验证用户权限（额外检查）
        if not current_user:
            raise HTTPException(status_code=401, detail="用户未认证")
        
        if not hasattr(current_user, 'role') or not current_user.role:
            raise HTTPException(status_code=403, detail="用户角色信息缺失")
        
        role_value = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
        if role_value != "admin":
            raise HTTPException(status_code=403, detail=f"需要管理员权限，当前角色: {role_value}")
        
        print(f"✅ 权限验证通过，用户: {getattr(current_user, 'username', 'unknown')}")
        
        # 2. 获取删除前的统计信息
        try:
            student_count = db.query(models.Student).count()
            relation_count = db.query(StudentClassRelation).count()
            class_count = db.query(Class).count()
            
            print(f"📊 删除前统计: 学生 {student_count}, 班级关系 {relation_count}, 班级 {class_count}")
        except Exception as e:
            print(f"⚠️  统计查询失败: {str(e)}")
            student_count = relation_count = class_count = 0
        
        # 3. 分步骤安全删除
        deleted_relations = 0
        deleted_students = 0
        deleted_classes = 0
        
        # 步骤1: 删除学生-班级关系
        try:
            print("🔗 删除学生-班级关系...")
            deleted_relations = db.query(StudentClassRelation).count()
            db.query(StudentClassRelation).delete(synchronize_session=False)
            db.commit()
            print(f"✅ 删除了 {deleted_relations} 个学生-班级关系")
        except Exception as e:
            print(f"❌ 删除学生-班级关系失败: {str(e)}")
            db.rollback()
            # 继续执行，不中断流程
        
        # 步骤2: 删除所有学生
        try:
            print("👥 删除所有学生...")
            deleted_students = db.query(models.Student).count()
            db.query(models.Student).delete(synchronize_session=False)
            db.commit()
            print(f"✅ 删除了 {deleted_students} 个学生")
        except Exception as e:
            print(f"❌ 删除学生失败: {str(e)}")
            db.rollback()
            # 尝试使用CRUD方法
            try:
                print("🔄 尝试使用CRUD方法删除学生...")
                deleted_students = student_crud.permanently_delete_all_students(db)
                print(f"✅ CRUD方法删除了 {deleted_students} 个学生")
            except Exception as crud_error:
                print(f"❌ CRUD方法也失败: {str(crud_error)}")
                db.rollback()
        
        # 步骤3: 可选删除所有班级（如果没有其他数据依赖）
        try:
            print("🏫 检查是否需要删除班级...")
            remaining_students = db.query(models.Student).count()
            if remaining_students == 0:
                print("📚 删除所有班级...")
                deleted_classes = db.query(Class).count()
                db.query(Class).delete(synchronize_session=False)
                db.commit()
                print(f"✅ 删除了 {deleted_classes} 个班级")
            else:
                print(f"⚠️  保留班级，因为还有 {remaining_students} 个学生")
        except Exception as e:
            print(f"⚠️  删除班级失败: {str(e)}")
            db.rollback()
            # 班级删除失败不影响主要功能
        
        # 步骤4: 重置自增ID序列
        try:
            print("🔄 重置自增ID序列...")
            db.execute(text("DELETE FROM sqlite_sequence WHERE name IN ('students', 'classes', 'student_class_relations')"))
            db.commit()
            print("✅ 自增ID序列已重置")
        except Exception as e:
            print(f"⚠️  重置序列失败: {str(e)}")
            db.rollback()
        
        # 步骤5: 验证删除结果
        try:
            final_student_count = db.query(models.Student).count()
            final_relation_count = db.query(StudentClassRelation).count()
            final_class_count = db.query(Class).count()
            
            print(f"📊 删除后统计: 学生 {final_student_count}, 班级关系 {final_relation_count}, 班级 {final_class_count}")
        except Exception as e:
            print(f"⚠️  最终统计失败: {str(e)}")
            final_student_count = final_relation_count = final_class_count = -1
        
        # 计算处理时间
        processing_time = time.time() - start_time
        
        # 构建结果消息
        success_parts = []
        if deleted_students > 0:
            success_parts.append(f"{deleted_students} 个学生")
        if deleted_relations > 0:
            success_parts.append(f"{deleted_relations} 个班级关系")
        if deleted_classes > 0:
            success_parts.append(f"{deleted_classes} 个班级")
        
        if success_parts:
            message = f"永久删除成功：删除了 {', '.join(success_parts)} (用时 {processing_time:.2f}s)"
        else:
            message = f"永久删除完成：数据库已经是空的 (用时 {processing_time:.2f}s)"
        
        print(f"🎉 {message}")
        
        return BaseResponse(message=message)
        
    except HTTPException:
        # 重新抛出HTTP异常（如权限错误）
        raise
    except Exception as e:
        # 处理其他异常
        processing_time = time.time() - start_time
        error_msg = f"永久删除失败 (用时 {processing_time:.2f}s): {str(e)}"
        print(f"❌ {error_msg}")
        
        # 确保事务回滚
        try:
            db.rollback()
        except:
            pass
        
        # 返回500错误而不是422
        raise HTTPException(status_code=500, detail=error_msg)

@router.post("/upload-file", response_model=dict)
async def upload_student_file(
    file: UploadFile = File(...),
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """上传并解析学生Excel文件"""
    import pandas as pd
    import io
    from pathlib import Path
    
    try:
        # 验证文件类型
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="只支持Excel文件(.xlsx, .xls)")
        
        # 读取文件内容
        contents = await file.read()
        
        # 使用pandas解析Excel
        try:
            # 尝试读取Excel文件
            df = pd.read_excel(io.BytesIO(contents))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Excel文件解析失败: {str(e)}")
        
        if df.empty:
            raise HTTPException(status_code=400, detail="Excel文件为空")
        
        # 转换为学生数据格式
        students = []
        for index, row in df.iterrows():
            try:
                student_data = {}
                
                # 字段映射 - 支持多种列名格式
                field_mappings = {
                    'real_name': ['姓名', '学生姓名', 'name', 'real_name'],
                    'student_no': ['学籍号', '学号', 'student_no', '全国学籍号'],  # 支持全国学籍号
                    'gender': ['性别', 'gender'],
                    'birth_date': ['出生日期', '生日', 'birth_date'],
                    'ethnicity': ['民族', 'ethnicity', '民族代码'],
                    'id_card': ['身份证号', '身份证', 'id_card'],
                    'home_address': ['家庭住址', '地址', 'address', 'home_address'],
                    'education_id': ['教育ID', 'education_id'],
                    # 新增直接班级字段映射
                    'grade_code': ['年级编号', 'grade_code'],
                    'class_code': ['班级编号', 'class_code'], 
                    'class_name': ['班级名称', 'class_name'],
                    'grade_name': ['年级名称', 'grade_name', '年级']
                }
                
                # 提取字段值
                for field_name, possible_columns in field_mappings.items():
                    value = None
                    for col_name in possible_columns:
                        if col_name in df.columns and pd.notna(row[col_name]):
                            value = str(row[col_name]).strip()
                            if value:
                                break
                    
                    if value:
                        student_data[field_name] = value
                
                # 验证必填字段
                if not student_data.get('real_name'):
                    continue  # 跳过没有姓名的行
                
                # 数据格式化
                if 'gender' in student_data:
                    gender_value = student_data['gender'].lower()
                    student_data['gender'] = 'male' if gender_value in ['男', 'm', 'male', '1'] else 'female'
                else:
                    student_data['gender'] = 'male'  # 默认值
                
                if 'ethnicity' not in student_data:
                    student_data['ethnicity'] = '汉族'  # 默认值
                
                students.append(student_data)
                
            except Exception as e:
                print(f"处理第{index+1}行数据时出错: {str(e)}")
                continue
        
        if not students:
            raise HTTPException(status_code=400, detail="没有找到有效的学生数据")
        
        return {
            "success": True,
            "total": len(students),
            "students": students,
            "message": f"文件解析成功，共找到 {len(students)} 条学生数据"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件处理失败: {str(e)}")

@router.post("/batch-import", response_model=dict)
async def batch_import_students(
    import_data: dict,
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """批量导入学生 - 优化版（异步任务+进度跟踪）"""
    from task_manager import create_import_task, run_async_task
    
    try:
        students_data = import_data.get('students', [])
        
        if not students_data:
            raise HTTPException(status_code=400, detail="没有学生数据")
        
        # 创建异步任务
        task_id = create_import_task()
        
        print(f"🚀 创建导入任务: {task_id}, 数据量: {len(students_data)}")
        
        # 启动异步导入任务
        run_async_task(optimized_batch_import_task, task_id, import_data)
        
        return {
            "success": True,
            "task_id": task_id,
            "total": len(students_data),
            "message": "导入任务已创建"
        }
        
    except Exception as e:
        error_msg = f"创建导入任务失败: {str(e)}"
        print(f"❌ {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)


def optimized_batch_import_task(task_id: str, import_data: dict) -> dict:
    """优化的批量导入任务 - 批量操作减少数据库查询"""
    import time
    import logging
    from task_manager import update_import_progress, ImportStage
    
    # 临时禁用SQLAlchemy SQL日志以提升性能
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    
    start_time = time.time()
    db = next(get_db())
    
    try:
        students_data = import_data.get('students', [])
        import_mode = import_data.get('mode', 'incremental')
        index_field = import_data.get('index_field', 'student_no')  # 索引字段：student_no 或 education_id
        auto_create_classes = import_data.get('auto_create_classes', True)
        
        total_count = len(students_data)
        print(f"📊 开始处理 {total_count} 条数据，模式: {import_mode}，索引字段: {index_field}")
        
        # 更新进度: 开始
        update_import_progress(task_id, ImportStage.PARSING, 0, total_count, "开始解析数据...")
        
        # 结果统计
        results = {
            'total': total_count,
            'success': 0,
            'updated': 0,
            'skipped': 0,
            'errors': [],
            'created_classes': 0,
            'relations_created': 0
        }
        
        # ===== 阶段1: 验证和格式化数据 =====
        update_import_progress(task_id, ImportStage.VALIDATING, 0, total_count, "验证数据格式...")
        
        valid_students = []
        for i, student_data in enumerate(students_data):
            try:
                formatted = format_student_data_fast(student_data)
                valid_students.append(formatted)
            except Exception as e:
                results['errors'].append(f"行{i+1}: {str(e)}")
            
            if (i + 1) % 100 == 0:
                update_import_progress(task_id, ImportStage.VALIDATING, i + 1, total_count, 
                                      f"已验证 {i+1}/{total_count}")
        
        update_import_progress(task_id, ImportStage.VALIDATING, total_count, total_count, 
                              f"验证完成: {len(valid_students)} 条有效数据")
        
        if not valid_students:
            raise ValueError("没有有效数据")
        
        # ===== 阶段2: 批量预处理 - 一次性查询所有现有数据 =====
        update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 0, len(valid_students), 
                              "预处理数据...")
        
        # 覆盖导入模式：先清空所有学生
        if import_mode == 'replace':
            print("  ⚠️ 覆盖导入模式：清空所有现有学生...")
            update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 0, len(valid_students), 
                                  "清空现有学生...")
            # 先删除所有学生-班级关联
            db.query(StudentClassRelation).delete(synchronize_session=False)
            # 再删除所有学生
            deleted_count = db.query(models.Student).delete(synchronize_session=False)
            db.commit()
            print(f"  ✅ 已清空 {deleted_count} 个学生")
            results['deleted'] = deleted_count
        
        # 一次性获取所有现有学生（根据索引字段）
        existing_students = {}
        if import_mode in ['incremental', 'fill_only']:
            if index_field == 'education_id':
                all_existing = db.query(models.Student.education_id, models.Student.id).filter(
                    models.Student.education_id.isnot(None),
                    models.Student.education_id != ''
                ).all()
                existing_students = {str(eid): sid for eid, sid in all_existing if eid}
            else:  # student_no
                all_existing = db.query(models.Student.student_no, models.Student.id).filter(
                    models.Student.student_no.isnot(None),
                    models.Student.student_no != ''
                ).all()
                existing_students = {str(sno): sid for sno, sid in all_existing if sno}
        
        # 收集所有班级编号
        class_codes_needed = set()
        for data in valid_students:
            if data.get('class_code'):
                class_codes_needed.add(data['class_code'])
        
        # 一次性获取所有现有班级
        existing_classes = {}
        if class_codes_needed:
            all_classes = db.query(Class.class_code, Class.id).filter(
                Class.class_code.in_(class_codes_needed)
            ).all()
            existing_classes = {code: cid for code, cid in all_classes}
        
        print(f"  预处理完成: 现有学生 {len(existing_students)}, 现有班级 {len(existing_classes)}")
        
        # ===== 阶段3: 创建缺失的班级 =====
        if auto_create_classes:
            classes_to_create = {}
            for data in valid_students:
                class_code = data.get('class_code')
                if class_code and class_code not in existing_classes and class_code not in classes_to_create:
                    classes_to_create[class_code] = {
                        'class_name': data.get('class_name'),
                        'grade_code': data.get('grade_code'),
                        'grade_name': data.get('grade_name')
                    }
            
            if classes_to_create:
                update_import_progress(task_id, ImportStage.CREATING_CLASSES, 0, len(classes_to_create),
                                      f"创建 {len(classes_to_create)} 个班级...")
                
                for i, (class_code, info) in enumerate(classes_to_create.items()):
                    try:
                        class_id = create_or_get_class(db, class_code, 
                                                       info.get('class_name'),
                                                       info.get('grade_code'),
                                                       info.get('grade_name'))
                        if class_id:
                            existing_classes[class_code] = class_id
                            results['created_classes'] += 1
                    except Exception as e:
                        print(f"  创建班级失败 {class_code}: {e}")
                    
                    if (i + 1) % 5 == 0:
                        update_import_progress(task_id, ImportStage.CREATING_CLASSES, i + 1, 
                                              len(classes_to_create), f"已创建 {i+1} 个班级")
                
                db.commit()
                print(f"  ✅ 班级创建完成: {results['created_classes']} 个")
        
        # ===== 阶段4: 批量创建学生（优化版 - 真正的批量插入） =====
        update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 0, len(valid_students),
                              "创建学生记录...")
        
        student_class_mapping = []  # [(student_no, class_code), ...]
        students_to_insert = []  # 待批量插入的学生对象
        
        for i, data in enumerate(valid_students):
            # 根据索引字段获取标识值
            if index_field == 'education_id':
                index_value = str(data.get('education_id', '')) if data.get('education_id') else ''
            else:
                index_value = str(data.get('student_no', '')) if data.get('student_no') else ''
            
            class_code = data.get('class_code')
            
            # 增量导入模式：跳过已存在的学生
            if import_mode == 'incremental' and index_value and index_value in existing_students:
                results['skipped'] += 1
                # 但仍需要建立关联
                if class_code:
                    student_class_mapping.append((index_value, class_code, index_field))
                continue
            
            # 填充数据模式：只更新已存在学生的空字段
            if import_mode == 'fill_only':
                if index_value and index_value in existing_students:
                    # 获取现有学生数据
                    try:
                        student_id = existing_students[index_value]
                        existing_student = db.query(models.Student).filter(
                            models.Student.id == student_id
                        ).first()
                        
                        if existing_student:
                            # 只填充空字段
                            invalid_fields = {'class_code', 'origin', 'grade_code', 'grade_name', 'class_name'}
                            fill_data = {}
                            for k, v in data.items():
                                if k in invalid_fields:
                                    continue
                                if v is not None and v != '':
                                    # 检查现有值是否为空
                                    existing_value = getattr(existing_student, k, None)
                                    if existing_value is None or existing_value == '':
                                        fill_data[k] = v
                            
                            # 调试日志
                            if results['updated'] < 3:
                                print(f"  📝 填充数据 {existing_student.real_name}: data={data}, fill_data={fill_data}")
                            
                            if fill_data:
                                db.query(models.Student).filter(
                                    models.Student.id == student_id
                                ).update(fill_data, synchronize_session=False)
                                results['updated'] += 1
                            else:
                                results['skipped'] += 1  # 没有需要填充的字段
                            
                            if class_code:
                                student_class_mapping.append((index_value, class_code, index_field))
                    except Exception as e:
                        results['errors'].append(f"填充失败 {index_value}: {str(e)}")
                else:
                    # 学生不存在，跳过（不创建）
                    results['skipped'] += 1
                continue
            
            # 准备新学生数据（不立即插入）- 用于增量导入和覆盖导入
            try:
                # 移除非Student模型字段
                invalid_fields = {'class_code', 'origin', 'grade_code', 'grade_name', 'class_name'}
                student_data = {k: v for k, v in data.items() if k not in invalid_fields}
                
                # 确保必填字段存在
                from datetime import date as date_type
                if 'enrollment_date' not in student_data:
                    student_data['enrollment_date'] = date_type.today()
                if 'status' not in student_data:
                    student_data['status'] = 'active'
                
                new_student = models.Student(**student_data)
                students_to_insert.append(new_student)
                
                if class_code and index_value:
                    student_class_mapping.append((index_value, class_code, index_field))
                    
            except Exception as e:
                results['errors'].append(f"创建失败 {data.get('real_name')}: {str(e)}")
            
            # 每200条更新一次进度，并提交更新
            if (i + 1) % 200 == 0:
                db.commit()  # 定期提交更新
                update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, i + 1, 
                                      len(valid_students), 
                                      f"已处理 {i+1}/{len(valid_students)} 个学生")
        
        # 提交填充数据模式的更新
        if import_mode == 'fill_only':
            db.commit()
            print(f"  ✅ 填充数据完成: 更新 {results['updated']}, 跳过 {results['skipped']}")
        
        # 批量插入所有新学生（一次性批量添加，单次提交）
        if students_to_insert:
            print(f"  📦 批量插入 {len(students_to_insert)} 个学生...")
            
            # 一次性添加所有学生到session
            db.add_all(students_to_insert)
            db.commit()
            
            update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 
                                  len(students_to_insert), len(students_to_insert),
                                  f"已插入 {len(students_to_insert)} 个学生")
            
            # 重新查询获取所有新插入学生的ID（根据索引字段）
            if index_field == 'education_id':
                new_index_values = [s.education_id for s in students_to_insert if s.education_id]
                if new_index_values:
                    new_students = db.query(models.Student.education_id, models.Student.id).filter(
                        models.Student.education_id.in_(new_index_values)
                    ).all()
                    for idx_val, sid in new_students:
                        existing_students[str(idx_val)] = sid
            else:
                new_student_nos = [s.student_no for s in students_to_insert if s.student_no]
                if new_student_nos:
                    new_students = db.query(models.Student.student_no, models.Student.id).filter(
                        models.Student.student_no.in_(new_student_nos)
                    ).all()
                    for sno, sid in new_students:
                        existing_students[str(sno)] = sid
            
            results['success'] = len(students_to_insert)
        
        print(f"  ✅ 学生处理完成: 创建 {results['success']}, 更新 {results['updated']}, 跳过 {results['skipped']}")
        
        # ===== 阶段5: 批量建立关联（一次性批量插入） =====
        if auto_create_classes and student_class_mapping:
            update_import_progress(task_id, ImportStage.BUILDING_RELATIONS, 0, 
                                  len(student_class_mapping), "建立学生-班级关联...")
            
            # 一次性获取所有现有关联
            student_ids = [existing_students.get(str(idx_val)) for idx_val, _, _ in student_class_mapping if str(idx_val) in existing_students]
            existing_relations = set()
            if student_ids:
                relations = db.query(
                    StudentClassRelation.student_id, 
                    StudentClassRelation.class_id
                ).filter(
                    StudentClassRelation.student_id.in_(student_ids),
                    StudentClassRelation.is_current == 1
                ).all()
                existing_relations = {(r[0], r[1]) for r in relations}
            
            # 准备批量创建关联
            from datetime import date
            relations_to_insert = []
            
            for index_value, class_code, idx_field in student_class_mapping:
                student_id = existing_students.get(str(index_value))
                class_id = existing_classes.get(class_code)
                
                if not student_id or not class_id:
                    continue
                
                if (student_id, class_id) in existing_relations:
                    continue
                
                # 获取班级所属学年（动态获取而非硬编码）
                class_obj = db.query(Class).filter(Class.id == class_id).first()
                academic_year = class_obj.academic_year if class_obj else "2025-2026"
                
                relations_to_insert.append(StudentClassRelation(
                    student_id=student_id,
                    class_id=class_id,
                    academic_year=academic_year,
                    status='active',
                    is_current=1,
                    join_date=date.today()
                ))
            
            # 批量插入所有关联（一次性批量添加，单次提交）
            if relations_to_insert:
                print(f"  📦 批量插入 {len(relations_to_insert)} 个关联...")
                
                db.add_all(relations_to_insert)
                db.commit()
                results['relations_created'] = len(relations_to_insert)
                
                update_import_progress(task_id, ImportStage.BUILDING_RELATIONS, 
                                      len(relations_to_insert), len(relations_to_insert),
                                      f"已建立 {len(relations_to_insert)} 个关联")
            
            print(f"  ✅ 关联建立完成: {results['relations_created']} 个")
        
        # ===== 完成 =====
        processing_time = time.time() - start_time
        results['processing_time'] = round(processing_time, 2)
        results['message'] = (
            f"导入完成！创建 {results['success']} 个学生，"
            f"更新 {results['updated']} 个，跳过 {results['skipped']} 个，"
            f"创建 {results['created_classes']} 个班级，"
            f"建立 {results['relations_created']} 个关联 "
            f"(用时 {processing_time:.1f}s)"
        )
        
        print(f"🎉 {results['message']}")
        return results
        
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        raise e
    finally:
        db.close()
        # 恢复SQLAlchemy日志级别
        logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

@router.get("/import-status/{task_id}", response_model=dict)
async def get_import_status(
    task_id: str,
    current_user = Depends(require_admin)
):
    """获取导入任务状态"""
    try:
        from task_manager import get_task_status
        
        task_status = get_task_status(task_id)
        if not task_status:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        return {
            "success": True,
            "data": task_status
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取任务状态失败: {str(e)}")

def async_batch_import_students_task(
    task_id: str,
    import_data: dict
) -> dict:
    """异步批量导入学生任务 - 带详细进度跟踪"""
    import time
    from task_manager import ImportStage, update_import_progress
    
    start_time = time.time()
    
    # 在异步任务中创建新的数据库会话
    db = next(get_db())
    
    try:
        students_data = import_data.get('students', [])
        import_mode = import_data.get('mode', 'incremental')
        auto_create_classes = import_data.get('auto_create_classes', True)
        
        if not students_data:
            raise ValueError("没有学生数据")
        
        total_count = len(students_data)
        print(f"🚀 异步导入任务 {task_id}: {total_count} 个学生，模式: {import_mode}")
        
        # 添加详细的调试日志
        print(f"📊 导入数据样本: {students_data[0] if students_data else 'None'}")
        
        # 阶段1: 解析Excel数据 (已完成，直接更新进度)
        update_import_progress(task_id, ImportStage.PARSING, total_count, total_count, 
                             f"Excel数据解析完成，共 {total_count} 条记录")
        
        # 阶段2: 验证数据格式
        update_import_progress(task_id, ImportStage.VALIDATING, 0, total_count, "开始验证数据格式...")
        
        valid_students = []
        validation_errors = []
        
        for i, student_data in enumerate(students_data):
            try:
                formatted_data = format_student_data_fast(student_data)
                valid_students.append(formatted_data)
                
                # 更新验证进度
                if (i + 1) % 50 == 0 or i == total_count - 1:
                    update_import_progress(task_id, ImportStage.VALIDATING, i + 1, total_count, 
                                         f"已验证 {i + 1}/{total_count} 条记录")
            except Exception as e:
                validation_errors.append(f"第{i+1}行: {str(e)}")
        
        if not valid_students:
            raise ValueError(f"没有有效的学生数据，验证错误: {len(validation_errors)} 个")
        
        # 初始化结果统计
        results = {
            'total': total_count,
            'valid': len(valid_students),
            'success': 0,
            'updated': 0,
            'skipped': 0,
            'errors': validation_errors,
            'processing_time': 0
        }
        
        # 阶段3: 处理学生信息
        update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 0, len(valid_students), 
                             "开始处理学生信息...")
        
        # 分批处理配置
        BATCH_SIZE = 50
        COMMIT_INTERVAL = 25
        
        # 预处理：构建现有学生索引
        existing_students_map = {}
        if import_mode in ['incremental', 'update']:
            existing_students = db.query(models.Student.student_no, models.Student.id).filter(
                models.Student.student_no.isnot(None)
            ).all()
            existing_students_map = {student_no: student_id for student_no, student_id in existing_students}
        
        # 收集需要创建的班级信息 - 使用字典存储完整班级信息
        # 格式: {class_code: {class_name, grade_code, grade_name}}
        classes_to_create = {}
        
        # 分批处理学生数据
        for batch_start in range(0, len(valid_students), BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, len(valid_students))
            batch_data = valid_students[batch_start:batch_end]
            
            # 处理当前批次
            for index, formatted_data in enumerate(batch_data):
                global_index = batch_start + index
                
                try:
                    # 根据导入模式处理
                    if import_mode == 'incremental':
                        student_no = formatted_data.get('student_no')
                        if student_no and student_no in existing_students_map:
                            results['skipped'] += 1
                            continue
                    
                    elif import_mode == 'update':
                        student_no = formatted_data.get('student_no')
                        if student_no and student_no in existing_students_map:
                            student_id = existing_students_map[student_no]
                            student_update = StudentUpdate(**{k: v for k, v in formatted_data.items() if v is not None})
                            student_crud.update_student(db, student_id, student_update)
                            results['updated'] += 1
                            continue
                    
                    # 创建新学生
                    student_create = StudentCreate(**formatted_data)
                    new_student = student_crud.create_student(db, student_create)
                    
                    # 更新索引
                    if formatted_data.get('student_no'):
                        existing_students_map[formatted_data['student_no']] = new_student.id
                    
                    # 收集班级信息 - 保存完整的班级信息（直接映射优先）
                    if auto_create_classes and formatted_data.get('class_code'):
                        class_code = formatted_data['class_code']
                        if class_code not in classes_to_create:
                            classes_to_create[class_code] = {
                                'class_name': formatted_data.get('class_name'),
                                'grade_code': formatted_data.get('grade_code'),
                                'grade_name': formatted_data.get('grade_name')
                            }
                    
                    results['success'] += 1
                    
                    # 更新进度
                    if (global_index + 1) % 10 == 0 or global_index == len(valid_students) - 1:
                        update_import_progress(task_id, ImportStage.PROCESSING_STUDENTS, 
                                             global_index + 1, len(valid_students),
                                             f"已处理 {global_index + 1}/{len(valid_students)} 个学生")
                        
                        # 定期提交学生创建
                        try:
                            db.commit()
                            print(f"✅ 学生批次 {global_index + 1} 已提交")
                        except Exception as e:
                            print(f"❌ 学生批次提交失败: {str(e)}")
                            db.rollback()
                            raise e
                
                except Exception as e:
                    error_msg = f"第{global_index+1}个学生处理失败: {str(e)}"
                    results['errors'].append(error_msg)
            
            # 定期提交事务
            try:
                db.commit()
            except Exception as e:
                db.rollback()
                print(f"⚠️  批次提交失败: {str(e)}")
        
        # 阶段4: 创建班级 - 使用完整班级信息（直接映射优先）
        if auto_create_classes and classes_to_create:
            update_import_progress(task_id, ImportStage.CREATING_CLASSES, 0, len(classes_to_create),
                                 f"开始创建 {len(classes_to_create)} 个班级...")
            
            created_classes = 0
            for i, (class_code, class_info) in enumerate(classes_to_create.items()):
                try:
                    # 使用完整的班级信息创建班级（直接映射优先，V1解析补充）
                    class_id = create_or_get_class(
                        db, 
                        class_code,
                        class_info.get('class_name'),
                        class_info.get('grade_code'),
                        class_info.get('grade_name')
                    )
                    if class_id:
                        created_classes += 1
                    
                    # 更新进度
                    update_import_progress(task_id, ImportStage.CREATING_CLASSES, i + 1, len(classes_to_create),
                                         f"已创建 {i + 1}/{len(classes_to_create)} 个班级")
                except Exception as e:
                    print(f"创建班级失败 {class_code}: {str(e)}")
            
            results['created_classes'] = created_classes
            
            # 提交班级创建
            try:
                db.commit()
                print(f"✅ 班级创建已提交到数据库")
            except Exception as e:
                print(f"❌ 班级创建提交失败: {str(e)}")
                db.rollback()
                raise e
        
        # 阶段5: 建立学生-班级关联 - 修复版
        if auto_create_classes:
            update_import_progress(task_id, ImportStage.BUILDING_RELATIONS, 0, results['success'],
                                 "开始建立学生-班级关联...")
            
            print(f"🔗 开始建立学生-班级关联，共 {results['success']} 个学生需要处理")
            
            relations_created = 0
            relation_errors = []
            
            # 遍历所有成功导入的学生数据
            for i, student_data in enumerate(valid_students):
                try:
                    student_no = student_data.get('student_no')
                    class_code = student_data.get('class_code')
                    
                    if not student_no or not class_code:
                        print(f"  ⚠️  跳过学生 {i+1}: 缺少学籍号或班级编号")
                        continue
                    
                    # 查找学生ID
                    if student_no not in existing_students_map:
                        print(f"  ⚠️  跳过学生 {i+1}: 学生不在映射表中 ({student_no})")
                        continue
                    
                    student_id = existing_students_map[student_no]
                    
                    # 查找班级
                    class_obj = db.query(Class).filter(Class.class_code == class_code).first()
                    if not class_obj:
                        error_msg = f"班级不存在: {class_code}"
                        relation_errors.append(error_msg)
                        print(f"  ❌ 学生 {student_no}: {error_msg}")
                        continue
                    
                    # 检查关联是否已存在
                    existing_relation = db.query(StudentClassRelation).filter(
                        StudentClassRelation.student_id == student_id,
                        StudentClassRelation.class_id == class_obj.id,
                        StudentClassRelation.is_current == 1
                    ).first()
                    
                    if existing_relation:
                        print(f"  ℹ️  学生 {student_no} 与班级 {class_code} 的关联已存在")
                        relations_created += 1  # 计入已存在的关联
                        continue
                    
                    # 创建新关联
                    try:
                        create_student_class_relation(db, student_id, class_obj.id)
                        relations_created += 1
                        print(f"  ✅ 成功建立关联: 学生 {student_no} -> 班级 {class_code}")
                        
                    except Exception as relation_error:
                        error_msg = f"创建关联失败: {str(relation_error)}"
                        relation_errors.append(error_msg)
                        print(f"  ❌ 学生 {student_no}: {error_msg}")
                    
                    # 更新进度
                    if (i + 1) % 10 == 0 or i == len(valid_students) - 1:
                        update_import_progress(task_id, ImportStage.BUILDING_RELATIONS, 
                                             i + 1, len(valid_students),
                                             f"已处理 {i + 1}/{len(valid_students)} 个学生，建立 {relations_created} 个关联")
                
                except Exception as e:
                    error_msg = f"处理学生 {i+1} 时异常: {str(e)}"
                    relation_errors.append(error_msg)
                    print(f"  ❌ {error_msg}")
            
            results['relations_created'] = relations_created
            results['relation_errors'] = relation_errors
            
            # 提交关联建立
            try:
                db.commit()
                print(f"✅ 学生-班级关联已提交到数据库")
            except Exception as e:
                print(f"❌ 关联建立提交失败: {str(e)}")
                db.rollback()
                raise e
            
            print(f"🎯 关联建立完成: 成功 {relations_created} 个，失败 {len(relation_errors)} 个")
            if relation_errors:
                print("❌ 关联建立错误:")
                for error in relation_errors[:5]:  # 只显示前5个错误
                    print(f"   - {error}")
                if len(relation_errors) > 5:
                    print(f"   ... 还有 {len(relation_errors) - 5} 个错误")
        
        # 阶段6: 完成导入
        processing_time = time.time() - start_time
        results['processing_time'] = round(processing_time, 2)
        
        success_rate = (results['success'] + results['updated']) / total_count * 100
        results['message'] = (
            f"导入完成！总计 {total_count} 个，"
            f"成功 {results['success']} 个，"
            f"更新 {results['updated']} 个，"
            f"跳过 {results['skipped']} 个，"
            f"失败 {len(results['errors'])} 个 "
            f"(成功率 {success_rate:.1f}%，用时 {processing_time:.1f}s)"
        )
        
        # 最终提交所有更改
        try:
            db.commit()
            print(f"✅ 数据库事务提交成功")
        except Exception as commit_error:
            print(f"❌ 数据库提交失败: {str(commit_error)}")
            db.rollback()
            raise commit_error
        
        print(f"🎉 异步导入任务完成: {task_id}")
        return results
        
    except Exception as e:
        # 确保事务回滚
        try:
            db.rollback()
            print(f"🔄 数据库事务已回滚")
        except:
            pass
        
        processing_time = time.time() - start_time
        error_msg = f"异步导入任务失败 (用时 {processing_time:.1f}s): {str(e)}"
        print(f"❌ {error_msg}")
        traceback.print_exc()
        raise e
    
    finally:
        # 确保数据库会话正确关闭
        try:
            db.close()
            print(f"🔒 数据库会话已关闭")
        except:
            pass

def format_student_data_fast(student_data: dict) -> dict:
    """
    格式化学生数据 - 第一性原则版本
    
    处理逻辑：
    1. 优先级1：直接使用Excel中已有的字段值（一对一映射）
    2. 优先级2：如果字段缺失，从V1编码解析补充
       - 班级编号 → 解析出年级编号、班级名称
       - 学籍号 → 提取身份证号 → 解析出生日期、性别、籍贯
    3. 优先级3：使用默认值
    """
    formatted_data = {}
    
    # ========== 第一步：直接字段映射（一对一对应） ==========
    field_mappings = [
        # 基本信息
        ('real_name', ['real_name', '姓名', '学生姓名']),
        ('student_no', ['student_no', '学籍号', '全国学籍号']),
        ('education_id', ['education_id', '教育ID']),
        ('id_card', ['id_card', '身份证号', '身份证']),
        ('gender', ['gender', '性别']),
        ('birth_date', ['birth_date', '出生日期', '生日']),
        ('ethnicity', ['ethnicity', '民族', '民族代码']),
        ('home_address', ['home_address', '家庭住址', '地址']),
        ('origin', ['origin', '学生来源', '籍贯']),
        # 班级相关字段 - 直接映射
        ('grade_code', ['grade_code', '年级编号']),
        ('class_code', ['class_code', '班级编号']),
        ('class_name', ['class_name', '班级名称']),
        ('grade_name', ['grade_name', '年级名称', '年级'])
    ]
    
    # 直接提取字段值
    for field_name, field_keys in field_mappings:
        value = None
        for key in field_keys:
            if key in student_data and student_data[key]:
                value = student_data[key]
                break
        
        if value is not None:
            value_str = str(value).strip()
            if value_str and value_str.lower() != 'nan':
                formatted_data[field_name] = value_str
    
    # ========== 第二步：V1编码补充（仅在字段缺失时） ==========
    
    # 2.1 从学籍号提取身份证号及相关信息
    if formatted_data.get('student_no'):
        student_no = formatted_data['student_no']
        
        # 检查是否是G+身份证号格式
        if student_no.upper().startswith('G') and len(student_no) == 19:
            id_card = student_no[1:]  # 去掉G，得到身份证号
            
            # 如果没有身份证号，从学籍号提取
            if not formatted_data.get('id_card'):
                formatted_data['id_card'] = id_card
            
            # 从身份证号解析其他信息（仅填充缺失字段）
            try:
                import sys
                import os
                current_dir = os.path.dirname(os.path.abspath(__file__))
                backend_dir = os.path.join(current_dir, '..', '..')
                if backend_dir not in sys.path:
                    sys.path.insert(0, backend_dir)
                
                from utils.id_card_utils import IDCardUtils
                
                info = IDCardUtils.parse_id_card(id_card)
                
                if info.is_valid:
                    # 仅在字段缺失时填充
                    if not formatted_data.get('birth_date') and info.birth_date:
                        formatted_data['birth_date'] = info.birth_date
                    
                    if not formatted_data.get('gender') and info.gender:
                        formatted_data['gender'] = info.gender
                    
                    if not formatted_data.get('origin') and info.province:
                        formatted_data['origin'] = info.province
                    
            except Exception as e:
                pass  # 静默处理异常
    
    # 2.2 从班级编号(V1编码)解析班级信息
    if formatted_data.get('class_code'):
        class_code = formatted_data['class_code']
        
        # 检查是否是V1编码格式（5位数字）
        if len(class_code) == 5 and class_code.isdigit():
            try:
                import re
                # V1编码格式: X-X-0-X-X (学段-年级-分隔符-校区-班级)
                match = re.match(r'^(\d)(\d)0(\d)(\d)$', class_code)
                
                if match:
                    segment = int(match.group(1))  # 学段
                    grade_level = int(match.group(2))  # 年级
                    campus_code = match.group(3)  # 校区
                    class_number = int(match.group(4))  # 班级序号
                    
                    # 学段映射
                    SEGMENT_MAP = {
                        1: {"name": "小学", "grades": {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 5: "五年级", 6: "六年级"}},
                        2: {"name": "初中", "grades": {1: "七年级", 2: "八年级", 3: "九年级"}},
                        3: {"name": "高中", "grades": {1: "高一", 2: "高二", 3: "高三"}}
                    }
                    
                    # 校区映射
                    CAMPUS_MAP = {"1": "主校区", "2": "分校区", "3": "新校区", "4": "东校区", "5": "西校区"}
                    
                    if segment in SEGMENT_MAP and grade_level in SEGMENT_MAP[segment]["grades"]:
                        # 仅在字段缺失时填充
                        if not formatted_data.get('grade_code'):
                            formatted_data['grade_code'] = f"{segment}{grade_level}"
                        
                        if not formatted_data.get('grade_name'):
                            formatted_data['grade_name'] = SEGMENT_MAP[segment]["grades"][grade_level]
                        
                        if not formatted_data.get('class_name'):
                            campus_name = CAMPUS_MAP.get(campus_code, f"校区{campus_code}")
                            formatted_data['class_name'] = f"{campus_name}{class_number}班"
                            
            except Exception as e:
                pass  # 静默处理异常
    
    # 2.3 年级编号与年级名称互补
    GRADE_CODE_MAP = {
        "11": "一年级", "12": "二年级", "13": "三年级", "14": "四年级", "15": "五年级", "16": "六年级",
        "21": "七年级", "22": "八年级", "23": "九年级",
        "31": "高一", "32": "高二", "33": "高三"
    }
    GRADE_NAME_MAP = {v: k for k, v in GRADE_CODE_MAP.items()}  # 反向映射
    
    if formatted_data.get('grade_code') and not formatted_data.get('grade_name'):
        grade_code = formatted_data['grade_code']
        if grade_code in GRADE_CODE_MAP:
            formatted_data['grade_name'] = GRADE_CODE_MAP[grade_code]
    
    elif formatted_data.get('grade_name') and not formatted_data.get('grade_code'):
        grade_name = formatted_data['grade_name']
        if grade_name in GRADE_NAME_MAP:
            formatted_data['grade_code'] = GRADE_NAME_MAP[grade_name]
    
    # ========== 第三步：数据格式转换 ==========
    
    # 出生日期转换 - 确保是Python date对象
    if 'birth_date' in formatted_data:
        from datetime import date, datetime
        birth_date_value = formatted_data['birth_date']
        if isinstance(birth_date_value, str):
            try:
                # 尝试多种日期格式
                for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d', '%d/%m/%Y', '%m/%d/%Y']:
                    try:
                        formatted_data['birth_date'] = datetime.strptime(birth_date_value, fmt).date()
                        break
                    except ValueError:
                        continue
                else:
                    # 如果所有格式都失败，删除该字段
                    print(f"  ⚠️  无法解析出生日期: {birth_date_value}")
                    del formatted_data['birth_date']
            except Exception as e:
                print(f"  ⚠️  出生日期转换失败: {e}")
                del formatted_data['birth_date']
        elif isinstance(birth_date_value, datetime):
            formatted_data['birth_date'] = birth_date_value.date()
        elif not isinstance(birth_date_value, date):
            # 如果不是date对象，删除该字段
            del formatted_data['birth_date']
    
    # 性别转换
    if 'gender' in formatted_data:
        gender_value = str(formatted_data['gender']).lower()
        if gender_value in ['男', 'm', 'male', '1']:
            formatted_data['gender'] = 'male'
        elif gender_value in ['女', 'f', 'female', '2', '0']:
            formatted_data['gender'] = 'female'
        # 如果已经是 male/female 则保持不变
    
    # 民族代码转换
    if 'ethnicity' in formatted_data:
        ethnicity_value = str(formatted_data['ethnicity'])
        ethnicity_map = {
            '1': '汉族', '01': '汉族', 
            '2': '蒙古族', '02': '蒙古族',
            '3': '回族', '03': '回族', 
            '4': '藏族', '04': '藏族',
            '5': '维吾尔族', '05': '维吾尔族',
            '6': '苗族', '06': '苗族',
            '7': '彝族', '07': '彝族',
            '8': '壮族', '08': '壮族',
            '9': '布依族', '09': '布依族',
            '10': '朝鲜族', '11': '满族',
            '12': '侗族', '13': '瑶族',
            '14': '白族', '15': '土家族',
            '16': '哈尼族', '17': '哈萨克族',
            '18': '傣族', '19': '黎族',
            '20': '傈僳族', '37': '仡佬族'
        }
        formatted_data['ethnicity'] = ethnicity_map.get(ethnicity_value, ethnicity_value)
    
    # ========== 第四步：必填字段验证和默认值 ==========
    
    # 必填字段验证
    if 'real_name' not in formatted_data:
        raise ValueError("缺少必填字段：姓名")
    
    # 设置默认值（仅在字段完全缺失时）
    formatted_data.setdefault('gender', 'male')
    formatted_data.setdefault('ethnicity', '汉族')
    formatted_data.setdefault('status', 'active')
    
    # 设置默认出生日期（如果没有提供且无法从身份证提取）
    if 'birth_date' not in formatted_data:
        from datetime import date
        formatted_data['birth_date'] = date(2015, 1, 1)  # 默认出生日期
    
    return formatted_data

def create_or_get_class(db: Session, class_code: str, class_name: str = None, grade_code: str = None, grade_name: str = None) -> Optional[int]:
    """
    创建或获取班级 - 第一性原则版本
    
    处理逻辑：
    1. 优先级1：直接使用传入的班级信息（class_name, grade_code, grade_name）
    2. 优先级2：如果信息缺失，从班级编号(V1编码)解析补充
    3. 检查班级是否已存在，存在则返回ID，不存在则创建
    """
    from datetime import date
    
    if not class_code:
        return None
    
    # 检查班级是否已存在
    existing_class = db.query(Class).filter(Class.class_code == class_code).first()
    if existing_class:
        return existing_class.id
    
    # 准备班级信息
    final_class_name = class_name
    final_grade_code = grade_code
    final_grade_name = grade_name
    
    # 如果信息不完整，尝试从V1编码解析
    if not final_class_name or not final_grade_code or not final_grade_name:
        # 检查是否是V1编码格式（5位数字）
        if len(class_code) == 5 and class_code.isdigit():
            import re
            match = re.match(r'^(\d)(\d)0(\d)(\d)$', class_code)
            
            if match:
                segment = int(match.group(1))
                grade_level = int(match.group(2))
                campus_code = match.group(3)
                class_number = int(match.group(4))
                
                SEGMENT_MAP = {
                    1: {"name": "小学", "grades": {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 5: "五年级", 6: "六年级"}},
                    2: {"name": "初中", "grades": {1: "七年级", 2: "八年级", 3: "九年级"}},
                    3: {"name": "高中", "grades": {1: "高一", 2: "高二", 3: "高三"}}
                }
                CAMPUS_MAP = {"1": "主校区", "2": "分校区", "3": "新校区", "4": "东校区", "5": "西校区"}
                
                if segment in SEGMENT_MAP and grade_level in SEGMENT_MAP[segment]["grades"]:
                    if not final_grade_code:
                        final_grade_code = f"{segment}{grade_level}"
                    if not final_grade_name:
                        final_grade_name = SEGMENT_MAP[segment]["grades"][grade_level]
                    if not final_class_name:
                        campus_name = CAMPUS_MAP.get(campus_code, f"校区{campus_code}")
                        final_class_name = f"{campus_name}{class_number}班"
    
    # 如果仍然缺少必要信息，使用默认值
    if not final_class_name:
        final_class_name = f"班级{class_code}"
    if not final_grade_code:
        final_grade_code = class_code[:2] if len(class_code) >= 2 else "11"
    if not final_grade_name:
        GRADE_CODE_MAP = {
            "11": "一年级", "12": "二年级", "13": "三年级", "14": "四年级", "15": "五年级", "16": "六年级",
            "21": "七年级", "22": "八年级", "23": "九年级",
            "31": "高一", "32": "高二", "33": "高三"
        }
        final_grade_name = GRADE_CODE_MAP.get(final_grade_code, f"年级{final_grade_code}")
    
    # 创建新班级
    try:
        # 动态获取当前系统学年
        from services.academic_year_service_simple import AcademicYearService
        academic_year_service = AcademicYearService(db)
        year_info = academic_year_service.get_current_academic_year()
        current_academic_year = year_info.get('current_academic_year', f"{date.today().year}-{date.today().year + 1}")
        
        # 计算学年开始日期
        start_year = int(current_academic_year.split('-')[0])
        
        new_class = Class(
            class_name=final_class_name,
            class_code=class_code,
            grade_code=final_grade_code,
            grade=final_grade_name,
            academic_year=current_academic_year,  # 使用动态学年
            status='active',
            max_student_count=50,
            current_student_count=0,
            start_date=date(start_year, 9, 1)
        )
        
        db.add(new_class)
        db.flush()
        
        return new_class.id
        
    except Exception as e:
        db.rollback()
        
        # 如果是唯一约束冲突，尝试查找现有班级
        if "UNIQUE constraint failed" in str(e) or "class_code" in str(e):
            existing_class = db.query(Class).filter(Class.class_code == class_code).first()
            if existing_class:
                return existing_class.id
        
        return None

# 保留旧函数名作为别名，保持向后兼容
def create_or_get_class_from_class_code(db: Session, class_code: str) -> Optional[int]:
    """根据班级编号创建或获取班级ID（向后兼容）"""
    return create_or_get_class(db, class_code)

def create_or_get_class_direct(db: Session, class_code: str, class_name: str, grade_code: str, grade_name: str) -> Optional[int]:
    """直接使用提供的班级信息创建或获取班级ID（向后兼容）"""
    return create_or_get_class(db, class_code, class_name, grade_code, grade_name)

def generate_grade_name_from_code(grade_code: str) -> str:
    """根据年级编号生成年级名称"""
    grade_map = {
        "11": "一年级", "12": "二年级", "13": "三年级", 
        "14": "四年级", "15": "五年级", "16": "六年级",
        "21": "七年级", "22": "八年级", "23": "九年级",
        "31": "高一", "32": "高二", "33": "高三"
    }
    return grade_map.get(grade_code, f"年级{grade_code}")

def generate_grade_code_from_name(grade_name: str) -> str:
    """根据年级名称生成年级编号 - 反向映射"""
    # 年级名称到编号的映射
    name_to_code_map = {
        "一年级": "11", "二年级": "12", "三年级": "13",
        "四年级": "14", "五年级": "15", "六年级": "16",
        "七年级": "21", "八年级": "22", "九年级": "23",
        "高一": "31", "高二": "32", "高三": "33",
        # 支持更多格式
        "1年级": "11", "2年级": "12", "3年级": "13",
        "4年级": "14", "5年级": "15", "6年级": "16",
        "7年级": "21", "8年级": "22", "9年级": "23",
        "初一": "21", "初二": "22", "初三": "23",
        "高中一年级": "31", "高中二年级": "32", "高中三年级": "33"
    }
    
    # 清理输入
    clean_name = str(grade_name).strip()
    
    # 直接匹配
    if clean_name in name_to_code_map:
        return name_to_code_map[clean_name]
    
    # 如果已经是数字编码，直接返回
    if clean_name.isdigit() and len(clean_name) == 2:
        return clean_name
    
    # 尝试提取数字
    import re
    numbers = re.findall(r'\d+', clean_name)
    if numbers:
        grade_num = int(numbers[0])
        if 1 <= grade_num <= 6:
            return f"1{grade_num}"  # 小学
        elif 7 <= grade_num <= 9:
            return f"2{grade_num - 6}"  # 初中
        elif 10 <= grade_num <= 12:
            return f"3{grade_num - 9}"  # 高中
    
    # 默认返回原值或生成编码
    return "11"  # 默认一年级

def create_student_class_relation(db: Session, student_id: int, class_id: int):
    """创建学生-班级关联"""
    try:
        # 检查关联是否已存在
        existing_relation = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.class_id == class_id,
            StudentClassRelation.is_current == 1
        ).first()
        
        if existing_relation:
            print(f"  ℹ️  学生-班级关联已存在")
            return  # 关联已存在
        
        # 动态获取当前系统学年
        from services.academic_year_service_simple import AcademicYearService
        academic_year_service = AcademicYearService(db)
        year_info = academic_year_service.get_current_academic_year()
        current_academic_year = year_info.get('current_academic_year', f"{date.today().year}-{date.today().year + 1}")
        
        # 创建新关联
        from datetime import date
        new_relation = StudentClassRelation(
            student_id=student_id,
            class_id=class_id,
            academic_year=current_academic_year,  # 使用动态学年
            status='active',
            is_current=1,
            join_date=date.today()
        )
        
        db.add(new_relation)
        db.flush()  # 获取ID但不提交
        
        # 更新班级学生数量
        class_obj = db.query(Class).filter(Class.id == class_id).first()
        if class_obj:
            current_count = db.query(StudentClassRelation).filter(
                StudentClassRelation.class_id == class_id,
                StudentClassRelation.is_current == 1
            ).count()
            class_obj.current_student_count = current_count
        
        print(f"  ✅ 创建学生-班级关联: 学生ID {student_id} -> 班级ID {class_id}")
        
    except Exception as e:
        print(f"  ❌ 学生-班级关联创建失败: {str(e)}")
        raise
