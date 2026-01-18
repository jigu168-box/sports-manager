#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学年升级与学生升年级API接口
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List
from pydantic import BaseModel

from database import get_db
from auth import get_current_user_from_token

from services.academic_year_promotion_service import AcademicYearPromotionService

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
):
    """获取当前用户（可选认证）"""
    if credentials:
        try:
            return get_current_user_from_token(credentials, db)
        except:
            pass
    return None

def require_admin(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db)
):
    """需要管理员权限"""
    user = get_current_user_from_token(credentials, db)
    if not user or user.role.value != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return user

router = APIRouter(prefix="/academic-year-promotion", tags=["学年升级管理"])

class PromotionRequest(BaseModel):
    new_academic_year: str
    dry_run: bool = False

class PromotionPreviewRequest(BaseModel):
    new_academic_year: str

@router.get("/analyze")
async def analyze_current_situation(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """分析当前学年和学生分布情况"""
    try:
        service = AcademicYearPromotionService(db)
        result = service.analyze_current_situation()
        
        if result['success']:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result['error']
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析失败: {str(e)}"
        )

@router.post("/preview")
async def preview_promotion(
    data: PromotionPreviewRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """预览升级计划"""
    try:
        service = AcademicYearPromotionService(db)
        result = service.preview_promotion(data.new_academic_year)
        
        if result['success']:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"预览失败: {str(e)}"
        )

@router.post("/create-classes")
async def create_new_year_classes(
    data: PromotionPreviewRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """创建新学年的班级结构"""
    try:
        service = AcademicYearPromotionService(db)
        result = service.create_new_academic_year_structure(data.new_academic_year)
        
        if result['success']:
            return {
                'success': True,
                'message': f'新学年班级结构创建完成',
                'data': result
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建班级结构失败: {str(e)}"
        )

@router.post("/promote-students")
async def promote_students(
    data: PromotionRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """执行学生升年级"""
    try:
        service = AcademicYearPromotionService(db)
        result = service.promote_students(data.new_academic_year, data.dry_run)
        
        if result['success']:
            action = "预览" if data.dry_run else "执行"
            return {
                'success': True,
                'message': f'学生升级{action}完成',
                'data': result
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"学生升级失败: {str(e)}"
        )

@router.post("/execute-full")
async def execute_full_promotion(
    data: PromotionRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """执行完整的学年升级流程"""
    try:
        service = AcademicYearPromotionService(db)
        result = service.execute_full_promotion(data.new_academic_year, data.dry_run)
        
        if result['success']:
            action = "预览" if data.dry_run else "执行"
            return {
                'success': True,
                'message': f'完整学年升级{action}完成',
                'data': result
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result['error']
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"完整升级失败: {str(e)}"
        )

@router.get("/promotion-history")
async def get_promotion_history(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取升级历史记录"""
    try:
        # 查询历史学年数据
        from sqlalchemy import text
        
        result = db.execute(text("""
            SELECT 
                academic_year,
                COUNT(DISTINCT class_id) as class_count,
                COUNT(DISTINCT student_id) as student_count,
                MIN(join_date) as start_date,
                MAX(COALESCE(leave_date, 'current')) as end_date
            FROM student_class_relations 
            GROUP BY academic_year
            ORDER BY academic_year DESC
        """)).fetchall()
        
        history = []
        for row in result:
            academic_year, class_count, student_count, start_date, end_date = row
            history.append({
                'academic_year': academic_year,
                'class_count': class_count,
                'student_count': student_count,
                'start_date': start_date,
                'end_date': end_date,
                'is_current': end_date == 'current'
            })
        
        return {
            'success': True,
            'history': history
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取历史记录失败: {str(e)}"
        )

@router.get("/grade-mapping")
async def get_grade_mapping():
    """获取年级升级映射规则"""
    try:
        service = AcademicYearPromotionService(None)  # 不需要数据库连接
        
        return {
            'success': True,
            'grade_promotion_map': service.GRADE_PROMOTION_MAP,
            'grade_code_promotion_map': service.GRADE_CODE_PROMOTION_MAP
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取映射规则失败: {str(e)}"
        )

# 如果需要独立运行测试
if __name__ == "__main__":
    import uvicorn
    from fastapi import FastAPI
    
    app = FastAPI(title="学年升级管理API测试")
    app.include_router(router, prefix="/api/v2")
    
    @app.get("/")
    async def root():
        return {"message": "学年升级管理API测试服务"}
    
    print("启动学年升级管理API测试服务...")
    print("访问 http://localhost:8002/docs 查看API文档")
    uvicorn.run(app, host="0.0.0.0", port=8002)