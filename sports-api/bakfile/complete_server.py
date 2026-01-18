#!/usr/bin/env python3
"""
完整版V2服务器 - 仅包含V2 API，清理V1路由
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
    from pydantic import BaseModel
    
    # 导入项目模块
    from config import settings
    from database import engine, SessionLocal, get_db, Base
    from models import User, Student, Class as ClassModel
    from schemas import (
        UserCreate, StudentCreate, StudentUpdate, StudentResponse,
        ClassCreate, ClassUpdate, ClassResponse
    )
    from auth import get_current_user, AuthService
    from crud import student_crud, class_crud, user_crud
    
    # 导入V2路由
    from routes.v2.main import v2_router
    
    # 导入国家标准路由
    from routes.national_standards import router as national_standards_router
    
    print("✅ 基础模块导入成功")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    exit(1)

# 创建FastAPI应用
app = FastAPI(
    title="体育教学辅助系统API V2",
    version="2.0.0",
    description="体育教学管理系统 - 仅V2 API版本",
    redirect_slashes=False  # 禁用trailing slash重定向，避免认证header丢失
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册V2路由
app.include_router(v2_router)

# 注册国家标准路由
app.include_router(national_standards_router)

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
        "message": "体育教学辅助系统API V2",
        "version": "2.0.0",
        "status": "running",
        "api_version": "v2_only",
        "description": "仅包含V2 API的完整版服务器"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0-v2-only",
        "timestamp": datetime.now().isoformat(),
        "message": "系统运行正常 - V2 API版本",
        "server_file": "complete_server.py",
        "api_version": "v2_only",
        "test_marker": "V2_SERVER_RUNNING"
    }

# V2调试端点
@app.post("/debug-v2-auth")
async def debug_v2_auth(user_credentials: dict, db: Session = Depends(get_db)):
    """V2认证调试端点"""
    try:
        username = user_credentials.get('username')
        password = user_credentials.get('password')
        
        if not username or not password:
            return {"error": "缺少用户名或密码", "step": "validation"}
        
        # 查找用户
        user = user_crud.get_user_by_username(db, username)
        if not user:
            return {"error": "用户不存在", "step": "find_user"}
        
        # 验证密码
        is_valid = AuthService.verify_password(password, user.hashed_password)
        if not is_valid:
            return {"error": "密码验证失败", "step": "verify_password"}
        
        # 检查状态
        if user.status.value != "active":
            return {"error": f"用户状态不是active: {user.status.value}", "step": "check_status"}
        
        return {
            "success": True,
            "user_id": user.id,
            "username": user.username,
            "role": user.role.value,
            "status": user.status.value,
            "debug_info": "V2认证调试成功"
        }
        
    except Exception as e:
        return {"error": str(e), "step": "exception"}

# V1 API重定向提示（帮助迁移）
@app.get("/api/v1/{path:path}")
async def v1_redirect_notice(path: str):
    """V1 API重定向提示"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: /api/v1/{path}",
        "v2_docs": "http://localhost:8001/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410  # Gone
    }

@app.post("/api/v1/{path:path}")
async def v1_post_redirect_notice(path: str):
    """V1 API POST重定向提示"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: POST /api/v1/{path}",
        "v2_docs": "http://localhost:8001/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410  # Gone
    }

@app.put("/api/v1/{path:path}")
async def v1_put_redirect_notice(path: str):
    """V1 API PUT重定向提示"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: PUT /api/v1/{path}",
        "v2_docs": "http://localhost:8001/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410  # Gone
    }

@app.delete("/api/v1/{path:path}")
async def v1_delete_redirect_notice(path: str):
    """V1 API DELETE重向提示"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: DELETE /api/v1/{path}",
        "v2_docs": "http://localhost:8001/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410  # Gone
    }

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 体育教学辅助系统 - V2专用服务器")
    print("=" * 60)
    print(f"🌐 服务器地址: http://localhost:8001")
    print(f"📚 API文档: http://localhost:8001/docs")
    print(f"❤️  健康检查: http://localhost:8001/health")
    print(f"ℹ️  系统信息: http://localhost:8001/api/system/info")
    print("")
    print("📋 可用API (仅V2):")
    print("  🔐 认证管理: /api/v2/auth/*")
    print("  🎓 学生管理: /api/v2/academic/students/*")
    print("  🏫 班级管理: /api/v2/academic/classes/*")
    print("  📅 学年管理: /api/v2/academic-year/*")
    print("  🏃 体测系统: /api/v2/sports/tests/*")
    print("  🏆 运动会: /api/v2/sports/meets/*")
    print("  📊 数据同步: /api/v2/sports/data-sync/*")
    print("  ⚙️  系统管理: /api/v2/admin/*")
    print("  📋 国家标准: /api/national-standards/*")
    print("")
    print("🔑 默认登录信息:")
    print("  用户名: admin")
    print("  密码: admin123")
    print("")
    print("⚠️  注意: V1 API已完全移除，请使用V2 API")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    uvicorn.run(
        "complete_server:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )