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
    
    # 其他过滤参数
    gender: Optional[GenderEnum] = Query(None, description="性别"),
    status: Optional[StatusEnum] = Query(None, description="状态"),
    ethnicity: Optional[str] = Query(None, description="民族"),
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
                class_ids_subquery = db.query(Class.id).filter(Class.class_code.in_(code_list)).subquery()
                student_ids = db.query(StudentClassRelation.student_id).filter(
                    StudentClassRelation.class_id.in_(class_ids_subquery),
                    StudentClassRelation.is_current == 1
                ).subquery()
                query = query.filter(models.Student.id.in_(student_ids))
                class_filter_applied = True
        
        # 2. 单个班级编号过滤
        elif class_code and not class_filter_applied:
            class_obj = db.query(Class).filter(Class.class_code == class_code).first()
            if class_obj:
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
            
            student_ids = db.query(StudentClassRelation.student_id).filter(
                StudentClassRelation.class_id.in_(class_ids_subquery),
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
    """高性能批量导入学生 - 异步任务模式"""
    try:
        # 导入任务管理器
        from task_manager import create_import_task, run_async_task, ImportStage, update_import_progress
        
        # 创建异步任务
        task_id = create_import_task()
        
        # 启动异步导入任务 - 修复数据库会话问题
        run_async_task(async_batch_import_students_task, task_id, import_data)
        
        return {
            "success": True,
            "task_id": task_id,
            "message": "导入任务已创建，请使用task_id查询进度"
        }
        
    except Exception as e:
        error_msg = f"创建导入任务失败: {str(e)}"
        print(f"❌ {error_msg}")
        raise HTTPException(status_code=500, detail=error_msg)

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
        
        # 收集需要创建的班级信息
        classes_to_create = set()
        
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
                    
                    # 收集班级信息
                    if auto_create_classes and formatted_data.get('class_code'):
                        classes_to_create.add(formatted_data['class_code'])
                    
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
        
        # 阶段4: 创建班级
        if auto_create_classes and classes_to_create:
            update_import_progress(task_id, ImportStage.CREATING_CLASSES, 0, len(classes_to_create),
                                 f"开始创建 {len(classes_to_create)} 个班级...")
            
            created_classes = 0
            for i, class_code in enumerate(classes_to_create):
                try:
                    class_id = create_or_get_class_from_class_code(db, class_code)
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
    """快速格式化学生数据 - 优化性能，支持直接字段映射和反向转换，包含身份证号自动提取"""
    formatted_data = {}
    
    # 高效字段映射
    field_mappings = [
        ('real_name', ['real_name', '姓名']),
        ('student_no', ['student_no', '学籍号', '全国学籍号']),
        ('education_id', ['education_id', '教育ID']),
        ('gender', ['gender', '性别']),
        ('birth_date', ['birth_date', '出生日期']),
        ('ethnicity', ['ethnicity', '民族', '民族代码']),
        ('home_address', ['home_address', '家庭住址']),
        ('id_card', ['id_card', '身份证号']),
        ('origin', ['origin', '学生来源']),
        # 班级相关字段 - 支持多种格式
        ('grade_code', ['grade_code', '年级编号']),
        ('class_code', ['class_code', '班级编号']),
        ('class_name', ['class_name', '班级名称']),
        ('grade_name', ['grade_name', '年级名称', '年级'])
    ]
    
    # 快速字段提取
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
    
    # 身份证号自动提取和填充
    if formatted_data.get('student_no') and not formatted_data.get('id_card'):
        student_no = formatted_data['student_no']
        # 检查是否是G+身份证号格式
        if student_no.startswith('G') and len(student_no) == 19:
            id_card = student_no[1:]  # 去掉G，得到身份证号
            print(f"  🆔 从学籍号提取身份证号: {student_no} → {id_card}")
            
            try:
                # 导入身份证工具类
                import sys
                import os
                current_dir = os.path.dirname(os.path.abspath(__file__))
                backend_dir = os.path.join(current_dir, '..', '..')
                sys.path.insert(0, backend_dir)
                
                from utils.id_card_utils import IDCardUtils
                
                # 验证身份证号有效性
                if IDCardUtils.validate_id_card(id_card):
                    formatted_data['id_card'] = id_card
                    print(f"  ✅ 身份证号验证通过: {id_card}")
                    
                    # 自动填充其他信息（如果没有提供）
                    auto_filled_data = IDCardUtils.auto_fill_student_info(formatted_data, id_card)
                    formatted_data.update(auto_filled_data)
                    
                    # 提取的信息日志
                    info = IDCardUtils.parse_id_card(id_card)
                    if info.is_valid:
                        print(f"  📋 自动填充信息: 出生日期={info.birth_date}, 性别={'男' if info.gender == 'male' else '女'}, 籍贯={info.province}")
                else:
                    # 即使验证失败，也保存提取的身份证号（可能是测试数据）
                    formatted_data['id_card'] = id_card
                    print(f"  ⚠️  身份证号验证失败，但已保存: {id_card}")
                    
            except Exception as e:
                print(f"  ❌ 身份证号处理异常: {str(e)}")
                # 即使身份证处理失败，也保存提取的身份证号
                formatted_data['id_card'] = id_card
    
    # 智能年级编号处理
    if 'grade_name' in formatted_data and 'grade_code' not in formatted_data:
        # 如果有年级名称但没有年级编号，进行反向转换
        grade_name = formatted_data['grade_name']
        grade_code = generate_grade_code_from_name(grade_name)
        formatted_data['grade_code'] = grade_code
        print(f"  🔄 年级名称转换: '{grade_name}' → 年级编号 '{grade_code}'")
    
    elif 'grade_code' in formatted_data and 'grade_name' not in formatted_data:
        # 如果有年级编号但没有年级名称，进行正向转换
        grade_code = formatted_data['grade_code']
        # 检查是否是年级名称格式（包含中文）
        if any('\u4e00' <= char <= '\u9fff' for char in grade_code):
            # 这实际上是年级名称，需要转换
            actual_grade_code = generate_grade_code_from_name(grade_code)
            formatted_data['grade_code'] = actual_grade_code
            formatted_data['grade_name'] = grade_code  # 原值作为年级名称
            print(f"  🔄 年级字段修正: '{grade_code}' → 年级编号 '{actual_grade_code}', 年级名称 '{grade_code}'")
        else:
            # 确实是年级编号，生成年级名称
            grade_name = generate_grade_name_from_code(grade_code)
            formatted_data['grade_name'] = grade_name
    
    # 快速数据转换
    if 'gender' in formatted_data:
        gender_value = formatted_data['gender'].lower()
        if gender_value in ['男', 'm', 'male', '1']:
            formatted_data['gender'] = 'male'
        elif gender_value in ['女', 'f', 'female', '2']:
            formatted_data['gender'] = 'female'
        else:
            formatted_data['gender'] = 'male'  # 默认值
    
    if 'ethnicity' in formatted_data:
        ethnicity_value = formatted_data['ethnicity']
        # 快速民族代码转换
        ethnicity_map = {
            '1': '汉族', '01': '汉族', '2': '蒙古族', '02': '蒙古族',
            '3': '回族', '03': '回族', '10': '朝鲜族', '11': '满族',
            '12': '侗族', '13': '瑶族', '15': '土家族', '37': '仡佬族'
        }
        formatted_data['ethnicity'] = ethnicity_map.get(ethnicity_value, ethnicity_value)
    
    # 必填字段验证
    if 'real_name' not in formatted_data:
        raise ValueError("缺少必填字段：姓名")
    
    # 设置默认值
    formatted_data.setdefault('gender', 'male')
    formatted_data.setdefault('ethnicity', '汉族')
    formatted_data.setdefault('status', 'active')
    
    # 设置默认出生日期（如果没有提供）
    if 'birth_date' not in formatted_data:
        from datetime import date
        # 根据学籍号推算大概的出生年份，或使用默认值
        formatted_data['birth_date'] = date(2010, 1, 1)  # 默认出生日期
    
    return formatted_data

def create_or_get_class_from_class_code(db: Session, class_code: str) -> Optional[int]:
    """根据班级编号创建或获取班级ID - 专门用于班级编号解析"""
    try:
        from datetime import date
        
        # 导入V1编码解析器
        import sys
        import os
        
        # 添加当前目录到路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        backend_dir = os.path.join(current_dir, '..', '..')
        sys.path.insert(0, backend_dir)
        
        # 直接导入解析器类
        from import_service import StudentNumberParser
        
        parser = StudentNumberParser()
        result = parser.parse_student_number(class_code)
        
        if not result.is_valid:
            print(f"  ⚠️  班级编号解析失败: {class_code} - {result.error_message}")
            return None
        
        print(f"  🏫 班级编号解析: {class_code}")
        print(f"    格式类型: {result.format_type.value}")
        
        # 生成班级信息
        if result.format_type.value == "v1_class_code":
            # V1编码格式的班级创建
            segment_info = parser.SEGMENT_MAP[result.segment]
            grade_name = segment_info["grades"][result.grade_level]
            
            # 生成V1格式的班级名称
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level, 
                result.campus_name,
                result.class_number
            )
            
            print(f"    解析结果: 学段={result.segment}({segment_info['name']}), 年级={result.grade_level}({grade_name})")
            print(f"    解析结果: 校区={result.campus_name}, 班级序号={result.class_number}")
            print(f"    生成信息: 年级编号={result.grade_code}, 班级名称={class_name}")
        else:
            # 传统格式的班级创建
            grade_info = parser.get_grade_info(result.grade_code)
            class_name = parser.generate_class_name(result.grade_code, result.class_number)
            grade_name = grade_info['grade'] if grade_info else f"年级{result.grade_code}"
            
            print(f"    解析结果: 年级编号={result.grade_code}, 班级序号={result.class_number}")
            print(f"    生成信息: 班级名称={class_name}, 年级名称={grade_name}")
        
        # 检查班级是否已存在
        existing_class = db.query(Class).filter(Class.class_code == class_code).first()
        if existing_class:
            print(f"  ✅ 使用现有班级: {existing_class.class_name} (ID: {existing_class.id})")
            return existing_class.id
        
        # 创建新班级
        if result.format_type.value == "v1_class_code":
            # V1编码格式的班级创建
            segment_info = parser.SEGMENT_MAP[result.segment]
            grade_name = segment_info["grades"][result.grade_level]
            
            new_class = Class(
                class_name=class_name,      # 主校区1班 (班级名称)
                class_code=class_code,      # 11011 (班级编号)
                grade_code=result.grade_code,  # 11 (年级编号)
                grade=grade_name,           # 一年级 (年级名称)
                academic_year="2024",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
        else:
            # 传统格式的班级创建
            grade_info = parser.get_grade_info(result.grade_code)
            new_class = Class(
                class_name=class_name,
                class_code=class_code,
                grade_code=result.grade_code,
                grade=grade_info['grade'] if grade_info else f"年级{result.grade_code}",
                academic_year="2024",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
        
        print(f"  📝 班级对象创建完成，准备保存到数据库...")
        
        try:
            db.add(new_class)
            db.flush()  # 获取ID但不提交
            db.commit()  # 立即提交班级创建
            
            print(f"  ✅ 班级编号解析创建成功: {class_name} (编号: {class_code}, ID: {new_class.id})")
            return new_class.id
            
        except Exception as e:
            print(f"  ❌ 班级编号解析创建失败: {str(e)}")
            db.rollback()  # 回滚当前事务
            
            # 如果是唯一约束冲突，尝试查找现有班级
            if "UNIQUE constraint failed" in str(e) or "class_code" in str(e):
                print(f"  🔍 唯一约束冲突，重新检查是否存在同编号班级...")
                try:
                    existing_class = db.query(Class).filter(Class.class_code == class_code).first()
                    if existing_class:
                        print(f"  ✅ 找到现有班级: {existing_class.class_name} (ID: {existing_class.id})")
                        return existing_class.id
                    else:
                        print(f"  ⚠️  未找到冲突的班级，可能是并发问题")
                except Exception as query_error:
                    print(f"  ❌ 查询现有班级失败: {str(query_error)}")
            
            return None
        
    except Exception as e:
        print(f"  ❌ 班级编号解析过程异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def create_or_get_class_direct(db: Session, class_code: str, class_name: str, grade_code: str, grade_name: str) -> Optional[int]:
    """直接使用提供的班级信息创建或获取班级ID"""
    try:
        from datetime import date
        
        # 如果没有提供年级名称，根据年级编号生成
        if not grade_name or grade_name == "未知年级":
            grade_name = generate_grade_name_from_code(grade_code)
        
        print(f"  🏫 直接班级创建: 编码={class_code}, 名称={class_name}, 年级编号={grade_code}, 年级名称={grade_name}")
        
        # 检查班级是否已存在
        existing_class = db.query(Class).filter(Class.class_code == class_code).first()
        if existing_class:
            print(f"  ✅ 使用现有班级: {existing_class.class_name} (ID: {existing_class.id})")
            return existing_class.id
        
        # 创建新班级
        new_class = Class(
            class_name=class_name,
            class_code=class_code,
            grade_code=grade_code,
            grade=grade_name,
            academic_year="2024",
            status='active',
            max_student_count=50,
            current_student_count=0,
            start_date=date(2024, 9, 1)
        )
        
        print(f"  📝 班级对象创建完成，准备保存到数据库...")
        
        try:
            db.add(new_class)
            db.flush()  # 获取ID但不提交
            db.commit()  # 立即提交班级创建
            
            print(f"  ✅ 直接创建班级成功: {class_name} (编码: {class_code}, ID: {new_class.id})")
            return new_class.id
            
        except Exception as e:
            print(f"  ❌ 直接班级创建数据库操作失败: {str(e)}")
            db.rollback()  # 回滚当前事务
            
            # 如果是唯一约束冲突，尝试查找现有班级
            if "UNIQUE constraint failed" in str(e) or "class_code" in str(e):
                print(f"  🔍 唯一约束冲突，重新检查是否存在同编号班级...")
                try:
                    existing_class = db.query(Class).filter(Class.class_code == class_code).first()
                    if existing_class:
                        print(f"  ✅ 找到现有班级: {existing_class.class_name} (ID: {existing_class.id})")
                        return existing_class.id
                    else:
                        print(f"  ⚠️  未找到冲突的班级，可能是并发问题")
                except Exception as query_error:
                    print(f"  ❌ 查询现有班级失败: {str(query_error)}")
            
            return None
        
    except Exception as e:
        print(f"  ❌ 直接班级创建过程异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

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

def create_or_get_class_from_student_no(db: Session, student_no: str) -> Optional[int]:
    """根据学籍号创建或获取班级ID"""
    try:
        # 导入必要的模块
        import sys
        import os
        from datetime import date
        
        # 添加当前目录到路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        backend_dir = os.path.join(current_dir, '..', '..')
        sys.path.insert(0, backend_dir)
        
        # 直接导入解析器类
        from import_service import StudentNumberParser
        
        parser = StudentNumberParser()
        result = parser.parse_student_number(student_no)
        
        if not result.is_valid:
            print(f"  ⚠️  学籍号解析失败: {student_no} - {result.error_message}")
            return None
        
        # 生成班级编码和名称
        if result.format_type.value == "v1_class_code":
            # V1格式: 使用完整的5位编码作为班级编号
            class_code = student_no  # 完整的5位编码 (如: 11011)
            
            # 生成V1格式的班级名称 (如: 主校区1班)
            class_name = parser.generate_v1_class_name(
                result.segment,
                result.grade_level, 
                result.campus_name,
                result.class_number
            )
        else:
            # 标准格式: 年级+班级
            class_code = f"{result.grade_code}{result.class_number:02d}"
            class_name = parser.generate_class_name(
                result.grade_code, 
                result.class_number
            )
        
        print(f"  🏫 准备创建/查找班级: {class_name} (编码: {class_code})")
        
        # 检查班级是否已存在
        existing_class = db.query(Class).filter(Class.class_code == class_code).first()
        if existing_class:
            print(f"  ✅ 使用现有班级: {class_name} (ID: {existing_class.id})")
            return existing_class.id
        
        # 创建新班级
        if result.format_type.value == "v1_class_code":
            # V1编码格式的班级创建
            segment_info = parser.SEGMENT_MAP[result.segment]
            grade_name = segment_info["grades"][result.grade_level]
            
            new_class = Class(
                class_name=class_name,      # 主校区1班 (班级名称)
                class_code=class_code,      # 11011 (班级编号)
                grade_code=result.grade_code,  # 11 (年级编号)
                grade=grade_name,           # 一年级 (年级名称)
                academic_year="2024",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
        else:
            # 传统格式的班级创建
            grade_info = parser.get_grade_info(result.grade_code)
            new_class = Class(
                class_name=class_name,
                class_code=class_code,
                grade_code=result.grade_code,
                grade=grade_info['grade'] if grade_info else f"年级{result.grade_code}",
                academic_year="2024",
                status='active',
                max_student_count=50,
                current_student_count=0,
                start_date=date(2024, 9, 1)
            )
        
        print(f"  📝 班级对象创建完成，准备保存到数据库...")
        
        try:
            db.add(new_class)
            db.flush()  # 获取ID但不提交
            db.commit()  # 立即提交班级创建
            
            print(f"  ✅ 创建班级成功: {class_name} (编码: {class_code}, ID: {new_class.id})")
            return new_class.id
            
        except Exception as e:
            print(f"  ❌ 班级创建数据库操作失败: {str(e)}")
            db.rollback()  # 回滚当前事务
            
            # 如果是唯一约束冲突，尝试查找现有班级
            if "UNIQUE constraint failed" in str(e) or "class_code" in str(e):
                print(f"  🔍 唯一约束冲突，重新检查是否存在同编号班级...")
                try:
                    # 重新开始事务并查询
                    existing_class = db.query(Class).filter(Class.class_code == class_code).first()
                    if existing_class:
                        print(f"  ✅ 找到现有班级: {existing_class.class_name} (ID: {existing_class.id})")
                        return existing_class.id
                    else:
                        print(f"  ⚠️  未找到冲突的班级，可能是并发问题")
                except Exception as query_error:
                    print(f"  ❌ 查询现有班级失败: {str(query_error)}")
            
            return None
        
    except Exception as e:
        print(f"  ❌ 班级创建过程异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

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
        
        # 创建新关联
        from datetime import date
        new_relation = StudentClassRelation(
            student_id=student_id,
            class_id=class_id,
            academic_year="2024",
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
