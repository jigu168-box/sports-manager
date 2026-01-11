# 体育教学辅助网站 - 班级管理API路由

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from crud import class_crud
from schemas import (
    ClassCreate, ClassUpdate, ClassResponse, PaginatedClassResponse, 
    SuccessResponse, ErrorResponse
)
from models import StatusEnum
from utils.class_code_utils import ClassCodeUtils, ClassCodeInfo
import models

# 创建路由器
router = APIRouter(prefix="/api/v1/classes", tags=["classes"])

@router.get("/", response_model=PaginatedClassResponse)
async def get_classes(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    grade: Optional[str] = Query(None, description="年级"),
    academic_year: Optional[str] = Query(None, description="学年"),
    status: Optional[str] = Query(None, description="状态"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    campus_id: Optional[int] = Query(None, description="校区ID (1=主校区, 2=分校区)"),
    db: Session = Depends(get_db)
):
    """
    获取班级列表
    
    支持分页、过滤和搜索
    """
    try:
        classes, total = class_crud.get_classes(
            db, 
            skip=skip, 
            limit=limit,
            grade=grade,
            academic_year=academic_year,
            status=status,
            search=search,
            campus_id=campus_id
        )
        
        # 计算分页信息
        total_pages = (total + limit - 1) // limit
        
        return PaginatedClassResponse(
            items=[ClassResponse.model_validate(class_obj) for class_obj in classes],
            total=total,
            page=skip // limit + 1,
            page_size=limit,
            total_pages=total_pages
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级列表失败: {str(e)}")

@router.get("/code/{class_code}", response_model=ClassResponse)
async def get_class_by_code(class_code: str, db: Session = Depends(get_db)):
    """
    根据班级编码获取班级信息
    """
    try:
        # 验证班级编码格式
        if not ClassCodeUtils.validate_class_code(class_code):
            raise HTTPException(status_code=400, detail="班级编码格式不正确")
        
        class_obj = class_crud.get_class_by_code(db, class_code)
        if not class_obj:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return ClassResponse.model_validate(class_obj)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级信息失败: {str(e)}")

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

# 班级编码相关API
@router.get("/codes/generate")
async def generate_class_code(
    campus_id: int = Query(..., description="校区ID (1=主校区, 2=分校区)"),
    grade_level: int = Query(..., description="年级 (1-9)"),
    class_number: int = Query(..., description="班级号 (1-9)")
):
    """
    生成班级编码
    """
    try:
        code = ClassCodeUtils.generate_class_code(campus_id, grade_level, class_number)
        info = ClassCodeUtils.parse_class_code(code)
        
        return {
            "code": code,
            "info": {
                "campus_name": info.campus_name,
                "grade_name": info.grade_name,
                "class_name": info.class_name,
                "full_name": info.full_name
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成班级编码失败: {str(e)}")

@router.get("/codes/parse/{class_code}")
async def parse_class_code(class_code: str):
    """
    解析班级编码
    """
    try:
        info = ClassCodeUtils.parse_class_code(class_code)
        if not info:
            raise HTTPException(status_code=400, detail="班级编码格式不正确")
        
        return {
            "code": class_code,
            "campus_id": info.campus_id,
            "grade_level": info.grade_level,
            "class_number": info.class_number,
            "campus_name": info.campus_name,
            "grade_name": info.grade_name,
            "class_name": info.class_name,
            "full_name": info.full_name
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析班级编码失败: {str(e)}")

@router.get("/codes/validate/{class_code}")
async def validate_class_code(class_code: str):
    """
    验证班级编码
    """
    try:
        is_valid = ClassCodeUtils.validate_class_code(class_code)
        
        result = {
            "code": class_code,
            "is_valid": is_valid
        }
        
        if is_valid:
            info = ClassCodeUtils.parse_class_code(class_code)
            if info:
                result["info"] = {
                    "campus_name": info.campus_name,
                    "grade_name": info.grade_name,
                    "class_name": info.class_name,
                    "full_name": info.full_name
                }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"验证班级编码失败: {str(e)}")

@router.get("/codes/search")
async def search_class_codes(
    keyword: str = Query(..., description="搜索关键词"),
    limit: int = Query(20, ge=1, le=100, description="返回结果数量")
):
    """
    搜索班级编码
    """
    try:
        results = ClassCodeUtils.search_class_codes(keyword)
        
        # 限制返回结果数量
        limited_results = results[:limit]
        
        return {
            "keyword": keyword,
            "total_found": len(results),
            "returned": len(limited_results),
            "results": [
                {
                    "code": code,
                    "campus_name": info.campus_name,
                    "grade_name": info.grade_name,
                    "class_name": info.class_name,
                    "full_name": info.full_name
                }
                for code, info in limited_results
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索班级编码失败: {str(e)}")

@router.get("/codes/statistics")
async def get_class_code_statistics():
    """
    获取班级编码统计信息
    """
    try:
        stats = ClassCodeUtils.get_class_statistics()
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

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