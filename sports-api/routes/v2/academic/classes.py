# 体育教学辅助网站 - 班级管理API路由 v2

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from database import get_db
from crud import class_crud
from schemas import (
    ClassCreate, ClassUpdate, ClassResponse, PaginatedClassResponse, 
    SuccessResponse, ErrorResponse
)
from models import StatusEnum, StudentClassRelation
import models

# 导入年级工具函数
from utils.grade_utils import (
    get_grade_name_by_code, get_grade_code_by_name, parse_class_code,
    generate_class_code, validate_grade_code, get_all_grade_options
)

# 创建路由器
router = APIRouter()

@router.delete("/deleteAll", response_model=SuccessResponse)
async def delete_all_classes(db: Session = Depends(get_db)):
    """
    清空所有班级（批量删除）
    """
    try:
        # 获取所有班级数量
        total_count = db.query(models.Class).count()
        
        if total_count == 0:
            return SuccessResponse(message="没有班级需要删除")
        
        # 删除所有班级
        db.query(models.Class).delete()
        db.commit()
        
        return SuccessResponse(message=f"成功删除了 {total_count} 个班级")
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量删除班级失败: {str(e)}")

@router.get("/export")
async def export_classes(
    format: str = Query("excel", description="导出格式: excel 或 csv"),
    db: Session = Depends(get_db)
):
    """
    导出班级数据
    """
    try:
        from fastapi.responses import StreamingResponse
        import io
        import pandas as pd
        
        # 获取所有班级数据
        classes = db.query(models.Class).filter(
            models.Class.status == StatusEnum.active
        ).all()
        
        # 准备导出数据
        export_data = []
        for class_obj in classes:
            # 获取班级学生数（修复：只计算有效的学生-班级关联）
            student_count = db.query(StudentClassRelation).join(
                models.Student, StudentClassRelation.student_id == models.Student.id
            ).filter(
                StudentClassRelation.class_id == class_obj.id,
                StudentClassRelation.is_current == 1,  # 使用1而不是True
                models.Student.status == StatusEnum.active  # 只计算活跃学生
            ).count()
            
            export_data.append({
                "班级编码": class_obj.class_code,
                "班级名称": class_obj.class_name,
                "年级": class_obj.grade_level,
                "学年": class_obj.academic_year,
                "班主任": class_obj.class_teacher_name or "未分配",
                "副班主任": class_obj.assistant_teacher_name or "未分配",
                "体育教师": getattr(class_obj, 'sports_teacher_name', None) or "未分配",
                "教室": getattr(class_obj, 'classroom', None) or "未分配",
                "最大学生数": class_obj.max_student_count,
                "当前学生数": student_count,
                "状态": "正常" if class_obj.status == StatusEnum.active else "停用",
                "创建时间": class_obj.created_at.strftime("%Y-%m-%d %H:%M:%S") if class_obj.created_at else "",
                "描述": getattr(class_obj, 'description', None) or ""
            })
        
        # 创建DataFrame
        df = pd.DataFrame(export_data)
        
        if format.lower() == "excel":
            # 导出Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='班级信息', index=False)
            output.seek(0)
            
            return StreamingResponse(
                io.BytesIO(output.read()),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": "attachment; filename=classes.xlsx"}
            )
        else:
            # 导出CSV
            output = io.StringIO()
            df.to_csv(output, index=False, encoding='utf-8-sig')
            output.seek(0)
            
            return StreamingResponse(
                io.BytesIO(output.getvalue().encode('utf-8-sig')),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=classes.csv"}
            )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出班级数据失败: {str(e)}")

@router.get("/", response_model=dict)
async def get_classes(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    status: Optional[str] = Query(None, description="状态"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db)
):
    """
    获取班级列表 - 简化版
    """
    try:
        # 构建基础查询
        query = db.query(models.Class)
        
        # 默认只显示活跃班级
        if status is None:
            query = query.filter(models.Class.status == StatusEnum.active)
        else:
            query = query.filter(models.Class.status == status)
        
        # 搜索过滤
        if search:
            query = query.filter(
                or_(
                    models.Class.class_name.contains(search),
                    models.Class.class_code.contains(search) if models.Class.class_code else False
                )
            )
        
        # 年级过滤
        if grade:
            # 支持按年级编号或年级名称过滤
            if grade.isdigit() and len(grade) == 2:
                # 按年级编号过滤
                query = query.filter(models.Class.grade_code == grade)
            else:
                # 按年级名称过滤
                query = query.filter(models.Class.grade == grade)
        
        # 学年过滤
        if academic_year:
            query = query.filter(models.Class.academic_year == academic_year)
        
        # 获取总数
        total = query.count()
        
        # 分页
        classes = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 增强班级数据
        enhanced_classes = []
        for class_obj in classes:
            # 获取班级学生数（修复：只计算有效的学生-班级关联）
            # 通过JOIN确保只计算存在的学生记录，避免计算孤立的关联记录
            student_count = db.query(StudentClassRelation).join(
                models.Student, StudentClassRelation.student_id == models.Student.id
            ).filter(
                StudentClassRelation.class_id == class_obj.id,
                StudentClassRelation.is_current == 1,  # 使用1而不是True，因为SQLite存储布尔值为整数
                models.Student.status == StatusEnum.active  # 只计算活跃学生
            ).count()
            
            class_dict = {
                "id": class_obj.id,
                "grade_code": class_obj.grade_code,  # 年级编号
                "class_code": class_obj.class_code,  # 班级编号
                "class_name": class_obj.class_name,  # 班级名称
                "grade": class_obj.grade,  # 年级名称
                "academic_year": class_obj.academic_year,
                "class_teacher_name": class_obj.class_teacher_name,
                "assistant_teacher_name": class_obj.assistant_teacher_name,
                "sports_teacher_name": getattr(class_obj, 'sports_teacher_name', None),
                "max_student_count": class_obj.max_student_count,
                "current_student_count": class_obj.current_student_count,
                "student_count": student_count,  # 修复后的实时计算学生数
                "status": class_obj.status,
                "start_date": class_obj.start_date,
                "end_date": class_obj.end_date,
                "created_at": class_obj.created_at,
                "updated_at": class_obj.updated_at,
                "classroom": getattr(class_obj, 'classroom', None),
                "description": getattr(class_obj, 'description', None)
            }
            enhanced_classes.append(class_dict)
        
        # 计算分页信息
        total_pages = (total + page_size - 1) // page_size
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "items": enhanced_classes
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级列表失败: {str(e)}")

@router.get("/{class_id}", response_model=ClassResponse)
async def get_class(class_id: int, db: Session = Depends(get_db)):
    """
    获取班级详细信息
    """
    try:
        class_obj = class_crud.get_class(db, class_id)
        if not class_obj:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return ClassResponse.model_validate(class_obj)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级信息失败: {str(e)}")

@router.post("/", response_model=ClassResponse, status_code=201)
async def create_class(class_data: ClassCreate, db: Session = Depends(get_db)):
    """
    创建新班级
    """
    try:
        # 创建班级
        new_class = class_crud.create_class(db, class_data)
        
        return ClassResponse.model_validate(new_class)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建班级失败: {str(e)}")

@router.put("/{class_id}", response_model=ClassResponse)
async def update_class(
    class_id: int, 
    class_data: ClassUpdate, 
    db: Session = Depends(get_db)
):
    """
    更新班级信息
    """
    try:
        # 更新班级信息
        updated_class = class_crud.update_class(db, class_id, class_data)
        if not updated_class:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return ClassResponse.model_validate(updated_class)
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新班级信息失败: {str(e)}")

@router.delete("/{class_id}", response_model=SuccessResponse)
async def delete_class(class_id: int, db: Session = Depends(get_db)):
    """
    删除班级（软删除）
    """
    try:
        # 删除班级
        success = class_crud.delete_class(db, class_id)
        if not success:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return SuccessResponse(message="班级删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除班级失败: {str(e)}")

@router.get("/{class_id}/students")
async def get_class_students(
    class_id: int,
    academic_year: Optional[str] = Query(None, description="学年"),
    db: Session = Depends(get_db)
):
    """
    获取班级学生列表
    """
    try:
        # 检查班级是否存在
        existing_class = class_crud.get_class(db, class_id)
        if not existing_class:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        # 获取班级学生
        students = class_crud.get_class_students(db, class_id, academic_year)
        
        return {
            "class_id": class_id,
            "class_name": existing_class.class_name,
            "student_count": len(students),
            "students": students
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级学生失败: {str(e)}")

# 简化的班级编码工具API
@router.get("/codes/generate")
async def generate_class_code_api(
    grade_code: str = Query(..., description="年级编号 (如11,12,21,31)"),
    campus_code: str = Query(..., description="校区编号 (01=主校区,02=分校区,03=新校区)"),
    class_number: int = Query(..., description="班级号 (1-9)")
):
    """
    生成班级编号
    """
    try:
        # 验证年级编号
        if not validate_grade_code(grade_code):
            raise HTTPException(status_code=400, detail="无效的年级编号")
        
        # 验证校区编号
        if campus_code not in ['01', '02', '03']:
            raise HTTPException(status_code=400, detail="无效的校区编号")
        
        # 验证班级号
        if not (1 <= class_number <= 9):
            raise HTTPException(status_code=400, detail="班级号必须在1-9之间")
        
        # 生成班级编号
        class_code = generate_class_code(grade_code, campus_code, str(class_number))
        
        # 解析为友好信息
        parsed_info = parse_class_code(class_code)
        
        return {
            "class_code": class_code,
            "grade_code": grade_code,
            "grade_name": parsed_info['grade_name'],
            "class_name": parsed_info['class_name'],
            "campus_name": parsed_info['campus_name'],
            "full_info": f"{parsed_info['grade_name']}{parsed_info['class_name']}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成班级编号失败: {str(e)}")

@router.get("/codes/parse/{class_code}")
async def parse_class_code_api(class_code: str):
    """
    解析班级编号
    """
    try:
        if len(class_code) != 5 or not class_code.isdigit():
            raise HTTPException(status_code=400, detail="班级编号格式不正确，应为5位数字")
        
        # 解析班级编号
        parsed_info = parse_class_code(class_code)
        
        return {
            "class_code": class_code,
            "grade_code": parsed_info['grade_code'],
            "grade_name": parsed_info['grade_name'],
            "campus_code": parsed_info['campus_code'],
            "campus_name": parsed_info['campus_name'],
            "class_number": parsed_info['class_number'],
            "class_name": parsed_info['class_name'],
            "full_name": f"{parsed_info['grade_name']}{parsed_info['class_name']}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析班级编号失败: {str(e)}")

@router.get("/options/grades")
async def get_grade_options():
    """
    获取年级选项
    """
    try:
        return {
            "grades": get_all_grade_options()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取年级选项失败: {str(e)}")