#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学年管理API - 精简版
快速实现核心接口
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List
from pydantic import BaseModel

# 假设这些依赖已存在
try:
    from database import get_db
    from auth import get_current_user, require_admin
except ImportError:
    # 如果依赖不存在，提供简单的替代
    def get_db():
        pass
    
    def get_current_user():
        return {"id": 1, "username": "admin"}
    
    def require_admin():
        return {"id": 1, "username": "admin", "is_admin": True}

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.academic_year_service_simple import AcademicYearService

router = APIRouter(prefix="/academic-year", tags=["学年管理"])

class AcademicYearUpdate(BaseModel):
    year_code: str

class AcademicYearResponse(BaseModel):
    success: bool
    current_academic_year: str
    year_name: str
    source: str
    error: str = None

@router.get("/current", response_model=Dict)
async def get_current_academic_year(db: Session = Depends(get_db)):
    """获取当前学年（公开接口）"""
    try:
        service = AcademicYearService(db)
        result = service.get_current_academic_year()
        return result
    except Exception as e:
        # 降级处理
        current_year = AcademicYearService.generate_current_year()
        return {
            'success': False,
            'current_academic_year': current_year,
            'year_name': f'{current_year}学年',
            'source': 'emergency_fallback',
            'error': str(e)
        }

@router.get("/options")
async def get_year_options(db: Session = Depends(get_db)):
    """获取学年选项"""
    try:
        service = AcademicYearService(db)
        current_year_info = service.get_current_academic_year()
        current_year = current_year_info['current_academic_year']
        options = service.generate_year_options(current_year)
        
        return {
            'success': True,
            'current_year': current_year,
            'options': options
        }
    except Exception as e:
        # 降级处理
        current_year = AcademicYearService.generate_current_year()
        service = AcademicYearService(None)  # 无数据库连接的服务
        options = service.generate_year_options(current_year)
        
        return {
            'success': False,
            'current_year': current_year,
            'options': options,
            'error': str(e)
        }

@router.put("/current")
async def set_current_academic_year(
    data: AcademicYearUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """设置当前学年"""
    try:
        service = AcademicYearService(db)
        result = service.set_current_academic_year(data.year_code, current_user.get('id'))
        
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
            detail=f"设置学年失败: {str(e)}"
        )

@router.post("/migrate-data")
async def migrate_existing_data(
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """迁移现有数据的学年信息（管理员）"""
    try:
        service = AcademicYearService(db)
        result = service.migrate_existing_data()
        
        return {
            'success': result['success'],
            'message': '数据迁移完成' if result['success'] else '数据迁移失败',
            'details': {
                'classes_updated': result['classes_updated'],
                'relations_updated': result['relations_updated'],
                'physical_tests_updated': result['physical_tests_updated'],
                'errors': result['errors']
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"数据迁移失败: {str(e)}"
        )

@router.get("/statistics")
async def get_year_statistics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取学年数据统计"""
    try:
        service = AcademicYearService(db)
        result = service.get_year_statistics()
        
        if result['success']:
            return result['data']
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
            detail=f"获取统计信息失败: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """健康检查接口"""
    try:
        current_year = AcademicYearService.generate_current_year()
        is_valid = AcademicYearService.validate_year_code(current_year)
        
        return {
            'status': 'healthy',
            'current_year': current_year,
            'year_valid': is_valid,
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

# 如果需要独立运行测试
if __name__ == "__main__":
    import uvicorn
    from fastapi import FastAPI
    
    app = FastAPI(title="学年管理API测试")
    app.include_router(router, prefix="/api/v2")
    
    @app.get("/")
    async def root():
        return {"message": "学年管理API测试服务"}
    
    print("启动学年管理API测试服务...")
    print("访问 http://localhost:8001/docs 查看API文档")
    uvicorn.run(app, host="0.0.0.0", port=8001)