#!/usr/bin/env python3
"""
创建一个干净的students API文件，只包含必要的功能
"""

def create_clean_api():
    content = '''# 体育教学辅助网站 - 学生管理API路由 v2
# 学生档案管理相关接口

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
from database import get_db
from crud import student_crud, class_crud
from schemas import (
    StudentCreate, StudentUpdate, StudentResponse, StudentDetailResponse,
    StudentListResponse, StudentQueryParams, BaseResponse, ErrorResponse
)
from models import GenderEnum, StatusEnum, SportsLevelEnum, StudentClassRelation, Class
from auth import get_current_user_from_token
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

def enhance_student_response(db: Session, student):
    """增强学生响应, 添加班级信息和字段映射"""
    # 获取学生当前的班级关联
    current_relation = db.query(StudentClassRelation).join(Class).filter(
        StudentClassRelation.student_id == student.id,
        StudentClassRelation.is_current == 1
    ).first()
    
    # 构建基础学生数据
    student_dict = {
        "id": student.id,
        "student_no": student.student_no,
        "name": student.real_name,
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

@router.get("/", response_model=dict)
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
    """获取学生列表"""
    try:
        query = db.query(models.Student)
        
        if status is None:
            query = query.filter(models.Student.status == StatusEnum.active)
        else:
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
        
        if class_id:
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id == class_id,
                StudentClassRelation.is_current == 1
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
        
        if grade:
            if grade.isdigit() and len(grade) == 2:
                class_ids = db.query(Class.id).filter(Class.grade_code == grade).subquery()
            else:
                class_ids = db.query(Class.id).filter(Class.grade == grade).subquery()
            
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id.in_(class_ids),
                StudentClassRelation.is_current == 1
            ).subquery()
            query = query.filter(models.Student.id.in_(student_ids))
        
        total = query.count()
        students = query.offset((page - 1) * page_size).limit(page_size).all()
        
        enhanced_students = []
        for student in students:
            enhanced_student = enhance_student_response(db, student)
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
    db: Session = Depends(get_db)
):
    """获取学生统计信息"""
    try:
        # 基础统计
        total_students = db.query(models.Student).count()
        
        # 年级统计
        grade_stats = db.query(
            Class.grade_code,
            Class.grade,
            func.count(StudentClassRelation.student_id).label('count')
        ).join(
            StudentClassRelation, Class.id == StudentClassRelation.class_id
        ).filter(
            StudentClassRelation.is_current == 1
        ).group_by(
            Class.grade_code, Class.grade
        ).all()
        
        # 班级统计
        class_stats = db.query(
            Class.class_code,
            Class.class_name,
            Class.grade_code,
            func.count(StudentClassRelation.student_id).label('count')
        ).join(
            StudentClassRelation, Class.id == StudentClassRelation.class_id
        ).filter(
            StudentClassRelation.is_current == 1
        ).group_by(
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
        unassigned_students = db.query(models.Student).outerjoin(
            StudentClassRelation,
            (models.Student.id == StudentClassRelation.student_id) & 
            (StudentClassRelation.is_current == 1)
        ).filter(StudentClassRelation.student_id.is_(None)).count()
        
        # 格式化返回数据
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
                class_code: {
                    "name": class_name,
                    "grade_code": grade_code,
                    "count": count
                }
                for class_code, class_name, grade_code, count in class_stats
            },
            "genderStats": {
                gender: count for gender, count in gender_stats if gender
            },
            "ethnicityStats": {
                ethnicity: count for ethnicity, count in ethnicity_stats if ethnicity
            },
            "statusStats": {
                status: count for status, count in status_stats if status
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
'''
    
    # 写入文件
    with open("backend/routes/v2/academic/students.py", 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("创建干净的students API文件完成")

if __name__ == "__main__":
    create_clean_api()