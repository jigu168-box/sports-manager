#!/usr/bin/env python3
"""
稳定版服务器 - 回滚后的简化版本
只包含核心功能，确保系统稳定运行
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
    from pydantic import BaseModel
    
    print("✅ 基础模块导入成功")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("请确保已安装必要的依赖包")
    exit(1)

# 请求模型
class LoginRequest(BaseModel):
    username: str
    password: str

# 创建FastAPI应用
app = FastAPI(
    title="体育教学辅助系统API - 稳定版",
    version="1.0.0-stable",
    description="回滚后的稳定版本，只包含核心功能"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 基础路由
@app.get("/")
async def root():
    return {
        "message": "体育教学辅助系统API - 稳定版",
        "version": "1.0.0-stable",
        "status": "running",
        "note": "系统已回滚到稳定状态",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0-stable",
        "timestamp": datetime.now().isoformat(),
        "message": "系统运行正常"
    }

# 简单的登录API
@app.post("/api/v1/auth/login")
async def login(credentials: LoginRequest):
    """简化的登录API"""
    # 简单验证
    if credentials.username == "admin" and credentials.password == "admin123":
        return {
            "access_token": "stable_token_12345",
            "token_type": "bearer",
            "message": "登录成功",
            "user": {
                "id": 1,
                "username": "admin",
                "role": "admin"
            }
        }
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

# 简单的学生API
@app.get("/api/v1/students/")
async def get_students():
    """简化的学生列表API"""
    return {
        "total": 0,
        "items": [],
        "message": "学生列表（稳定版）",
        "page": 1,
        "page_size": 10
    }

@app.post("/api/v1/students/")
async def create_student(student_data: dict):
    """简化的创建学生API"""
    return {
        "id": 1,
        "message": "学生创建成功（稳定版）",
        "data": student_data
    }

# 简单的班级API
@app.get("/api/v1/classes/")
async def get_classes():
    """简化的班级列表API"""
    return {
        "total": 0,
        "items": [],
        "message": "班级列表（稳定版）",
        "page": 1,
        "page_size": 10
    }

@app.post("/api/v1/classes/")
async def create_class(class_data: dict):
    """简化的创建班级API"""
    return {
        "id": 1,
        "message": "班级创建成功（稳定版）",
        "data": class_data
    }

# 系统信息API
@app.get("/api/system/info")
async def system_info():
    """系统信息"""
    return {
        "name": "体育教学辅助系统",
        "version": "1.0.0-stable",
        "status": "stable",
        "features": [
            "基础认证功能",
            "学生管理（简化版）",
            "班级管理（简化版）",
            "系统健康检查"
        ],
        "endpoints": {
            "auth": [
                "POST /api/v1/auth/login"
            ],
            "students": [
                "GET /api/v1/students/",
                "POST /api/v1/students/"
            ],
            "classes": [
                "GET /api/v1/classes/",
                "POST /api/v1/classes/"
            ]
        }
    }

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 体育教学辅助系统 - 稳定版服务器")
    print("=" * 60)
    print(f"🌐 服务器地址: http://localhost:8001")
    print(f"📚 API文档: http://localhost:8001/docs")
    print(f"❤️  健康检查: http://localhost:8001/health")
    print(f"ℹ️  系统信息: http://localhost:8001/api/system/info")
    print("")
    print("📋 可用API:")
    print("  🔐 POST /api/v1/auth/login - 登录")
    print("  👥 GET  /api/v1/students/ - 学生列表")
    print("  👥 POST /api/v1/students/ - 创建学生")
    print("  🏫 GET  /api/v1/classes/ - 班级列表")
    print("  🏫 POST /api/v1/classes/ - 创建班级")
    print("")
    print("🔑 默认登录信息:")
    print("  用户名: admin")
    print("  密码: admin123")
    print("")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=8001)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"\n❌ 服务器启动失败: {e}")
        print("请检查端口8001是否被占用")