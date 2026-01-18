#!/usr/bin/env python3
"""
修复学生API响应 - 添加班级信息和字段映射
"""

def create_enhanced_student_response():
    """创建增强的学生响应函数"""
    
    enhanced_api_code = '''
# 在 sports-api/routes/v2/academic/students.py 中添加增强的响应处理

from sqlalchemy.orm import joinedload
from models import Student, Class, StudentClassRelation

def enhance_student_with_class_info(db: Session, student):
    """为学生添加班级信息"""
    # 获取学生当前的班级关联
    current_relation = db.query(StudentClassRelation).filter(
        StudentClassRelation.student_id == student.id,
        StudentClassRelation.is_current == True
    ).first()
    
    # 构建增强的学生数据
    student_data = {
        "id": student.id,
        "student_no": student.student_no,
        "name": student.real_name,  # 映射 real_name 到 name
        "real_name": student.real_name,
        "gender": student.gender,
        "birth_date": student.birth_date,
        "ethnicity": student.ethnicity,
        "id_card": student.id_card,
        "education_id": student.education_id,
        "home_address": student.home_address,
        "health_status": student.health_status,
        "allergy_info": student.allergy_info,
        "special_notes": student.special_notes,
        "status": student.status,
        "enrollment_date": student.enrollment_date,
        "graduation_date": student.graduation_date,
        "created_at": student.created_at,
        "updated_at": student.updated_at,
        
        # 添加班级信息
        "class_id": None,
        "class_name": None,
        "class_code": None,
        "grade": None,
        "academic_year": None
    }
    
    if current_relation:
        # 获取班级信息
        class_obj = db.query(Class).filter(Class.id == current_relation.class_id).first()
        if class_obj:
            student_data.update({
                "class_id": class_obj.id,
                "class_name": class_obj.class_name,
                "class_code": class_obj.class_code,
                "grade": str(class_obj.grade_level),  # 转换为字符串
                "academic_year": current_relation.academic_year
            })
    
    return student_data

# 修改 get_students 函数
@router.get("/", response_model=dict)  # 改为dict以支持自定义字段
async def get_students(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    class_id: Optional[int] = Query(None, description="班级ID"),
    grade: Optional[str] = Query(None, description="年级"),
    gender: Optional[GenderEnum] = Query(None, description="性别"),
    status: Optional[StatusEnum] = Query(None, description="状态"),
    db: Session = Depends(get_db)
):
    """获取学生列表 - 增强版"""
    try:
        # 构建基础查询
        query = db.query(Student)
        
        # 默认只显示活跃学生
        if status is None:
            query = query.filter(Student.status == StatusEnum.active)
        else:
            query = query.filter(Student.status == status.value)
        
        # 搜索过滤
        if search:
            query = query.filter(
                or_(
                    Student.real_name.contains(search),
                    Student.student_no.contains(search)
                )
            )
        
        # 性别过滤
        if gender:
            query = query.filter(Student.gender == gender.value)
        
        # 班级过滤
        if class_id:
            # 通过关联表过滤班级
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id == class_id,
                StudentClassRelation.is_current == True
            ).subquery()
            query = query.filter(Student.id.in_(student_ids))
        
        # 年级过滤
        if grade:
            # 通过班级的年级过滤
            class_ids = db.query(Class.id).filter(Class.grade_level == int(grade)).subquery()
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id.in_(class_ids),
                StudentClassRelation.is_current == True
            ).subquery()
            query = query.filter(Student.id.in_(student_ids))
        
        # 获取总数
        total = query.count()
        
        # 分页
        students = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 增强学生数据
        enhanced_students = []
        for student in students:
            enhanced_student = enhance_student_with_class_info(db, student)
            enhanced_students.append(enhanced_student)
        
        # 计算分页信息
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
'''
    
    return enhanced_api_code

def create_class_code_fix():
    """创建班级编码修复函数"""
    
    fix_code = '''
# 修复班级编码的SQL脚本
UPDATE classes 
SET class_code = CASE 
    WHEN id = 1 THEN '11013'
    WHEN id = 2 THEN '11014' 
    WHEN id = 3 THEN '11011'
    WHEN id = 4 THEN '12011'
    WHEN id = 5 THEN '11012'
    ELSE PRINTF('%02d%02d%d', grade_level, 1, id)
END
WHERE class_code IS NULL;
'''
    
    return fix_code

if __name__ == "__main__":
    print("🔧 学生API响应修复方案")
    print("=" * 50)
    
    print("\n1️⃣ 增强的学生API代码:")
    print(create_enhanced_student_response())
    
    print("\n2️⃣ 班级编码修复SQL:")
    print(create_class_code_fix())
    
    print("\n✅ 修复方案生成完成")
    print("请手动应用这些修改到相应的文件中")