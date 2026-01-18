#!/usr/bin/env python3
"""
修复版的主服务器 - 逐步添加功能
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta, date

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root.parent))
sys.path.insert(0, str(project_root / "services"))

try:
    from fastapi import FastAPI, HTTPException, Query, Depends, status
    from fastapi.middleware.cors import CORSMiddleware
    from sqlalchemy.orm import Session
    import uvicorn
    from typing import Optional
    
    # 导入项目模块
    from config import settings
    from database import engine, SessionLocal, get_db, Base
    from models import User, Student, Class as ClassModel
    from auth import get_current_user
    
    print("✅ 基础模块导入成功")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    exit(1)

# 创建FastAPI应用
app = FastAPI(
    title="体育教学辅助系统API",
    version="1.0.0",
    description="修复版的体育教学管理系统"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建数据库表
@app.on_event("startup")
async def startup_event():
    """应用启动时创建数据库表"""
    try:
        from sqlalchemy import inspect
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        if 'schools' not in existing_tables:
            Base.metadata.create_all(bind=engine)
            print("✅ 数据库表创建成功")
        else:
            print("✅ 数据库表已存在，跳过创建")
            
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")

# 基础路由
@app.get("/")
async def root():
    return {
        "message": "体育教学辅助系统API",
        "version": "1.0.0-fixed",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0-fixed",
        "timestamp": datetime.now().isoformat()
    }

# V2 API路由 - 学年管理
@app.get("/api/v2/academic-year/health")
async def academic_year_health_check_v2():
    """学年管理健康检查（V2 API）"""
    try:
        # 直接导入，不使用复杂的路径操作
        from academic_year_service_simple import AcademicYearService
        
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

@app.get("/api/v2/academic-year/current")
async def get_current_academic_year_v2(db: Session = Depends(get_db)):
    """获取当前学年（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        result = service.get_current_academic_year()
        return result
    except Exception as e:
        # 降级处理
        try:
            from academic_year_service_simple import AcademicYearService
            current_year = AcademicYearService.generate_current_year()
            return {
                'success': False,
                'current_academic_year': current_year,
                'year_name': f'{current_year}学年',
                'source': 'emergency_fallback',
                'error': str(e)
            }
        except Exception as fallback_error:
            # 最终降级
            current_year = datetime.now().year
            academic_year = f"{current_year}-{current_year + 1}" if datetime.now().month >= 9 else f"{current_year - 1}-{current_year}"
            return {
                'success': False,
                'current_academic_year': academic_year,
                'year_name': f'{academic_year}学年',
                'source': 'hardcoded_fallback',
                'error': f"原始错误: {str(e)}, 降级错误: {str(fallback_error)}"
            }

@app.get("/api/v2/academic-year/options")
async def get_year_options_v2(db: Session = Depends(get_db)):
    """获取学年选项（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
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
        try:
            from academic_year_service_simple import AcademicYearService
            current_year = AcademicYearService.generate_current_year()
            service = AcademicYearService(None)
            options = service.generate_year_options(current_year)
            
            return {
                'success': False,
                'current_year': current_year,
                'options': options,
                'error': str(e)
            }
        except Exception as fallback_error:
            # 最终降级
            current_year = datetime.now().year
            academic_year = f"{current_year}-{current_year + 1}" if datetime.now().month >= 9 else f"{current_year - 1}-{current_year}"
            
            return {
                'success': False,
                'current_year': academic_year,
                'options': [
                    {
                        'value': academic_year,
                        'label': f'{academic_year}学年',
                        'is_current': True,
                        'is_recommended': False
                    }
                ],
                'error': f"原始错误: {str(e)}, 降级错误: {str(fallback_error)}"
            }

@app.put("/api/v2/academic-year/current")
async def set_current_academic_year_v2(
    year_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """设置当前学年（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        year_code = year_data.get('year_code')
        
        if not year_code:
            raise HTTPException(status_code=400, detail="缺少year_code参数")
        
        result = service.set_current_academic_year(year_code, current_user.id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置学年失败: {str(e)}")

@app.get("/api/v2/academic-year/statistics")
async def get_year_statistics_v2(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取学年数据统计（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        result = service.get_year_statistics()
        
        if result['success']:
            return result['data']
        else:
            raise HTTPException(status_code=500, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

@app.post("/api/v2/academic-year/migrate-data")
async def migrate_existing_data_v2(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """迁移现有数据的学年信息（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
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
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据迁移失败: {str(e)}")

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 体育教学辅助系统 - 修复版FastAPI服务器")
    print("=" * 60)
    print(f"🌐 服务器地址: http://localhost:8001")
    print(f"📚 API文档: http://localhost:8001/docs")
    print(f"❤️  健康检查: http://localhost:8001/health")
    print("")
    print("📅 学年管理API (V2):")
    print("  📅 GET  /api/v2/academic-year/current - 获取当前学年")
    print("  📋 GET  /api/v2/academic-year/options - 获取学年选项")
    print("  ✏️  PUT  /api/v2/academic-year/current - 设置当前学年")
    print("  📊 GET  /api/v2/academic-year/statistics - 获取统计")
    print("  ❤️  GET  /api/v2/academic-year/health - 健康检查")
    print("  🔄 POST /api/v2/academic-year/migrate-data - 迁移数据")
    print("")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    uvicorn.run(
        "simple_fastapi_fixed:app",
        host="0.0.0.0",
        port=8001,
        reload=False
    )