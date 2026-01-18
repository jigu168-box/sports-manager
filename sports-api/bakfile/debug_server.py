#!/usr/bin/env python3
"""
调试版本的服务器 - 逐步添加功能来找出问题
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root.parent))

try:
    from fastapi import FastAPI, HTTPException, Depends
    from fastapi.middleware.cors import CORSMiddleware
    from sqlalchemy.orm import Session
    import uvicorn
    
    print("✅ 基础导入成功")
    
    # 导入项目模块
    from config import settings
    from database import get_db
    
    print("✅ 配置和数据库导入成功")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    exit(1)

# 创建FastAPI应用
app = FastAPI(
    title="调试版体育教学辅助系统API",
    version="1.0.0-debug",
    description="调试版本"
)

print("✅ FastAPI应用创建成功")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("✅ CORS中间件添加成功")

# 基础路由
@app.get("/")
async def root():
    return {
        "message": "调试版体育教学辅助系统API",
        "version": "1.0.0-debug",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0-debug",
        "timestamp": datetime.now().isoformat()
    }

print("✅ 基础路由定义成功")

# V2 API路由
@app.get("/api/v2/academic-year/health")
async def academic_year_health_check_v2():
    """学年管理健康检查（V2 API）"""
    try:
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

print("✅ V2 API路由定义成功")

if __name__ == "__main__":
    print("🚀 启动调试版服务器...")
    print(f"🌐 服务器地址: http://localhost:8003")
    print(f"📚 API文档: http://localhost:8003/docs")
    print(f"❤️  健康检查: http://localhost:8003/health")
    print(f"📅 学年健康检查: http://localhost:8003/api/v2/academic-year/health")
    
    uvicorn.run(
        "debug_server:app",
        host="0.0.0.0",
        port=8003,
        reload=False
    )