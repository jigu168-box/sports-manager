"""
体育教学辅助网站 - 主应用入口
生产环境优化版本
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import uvicorn
import time

from config import settings
from database import engine, Base, get_db
from routes import auth, users, students, classes, national_standards
from routes.v2.main import v2_router
from routes.v2.sports import dashboard # Import new dashboard router
from routes.v2.class_match import router as class_match_router # Import class match router

from middleware.simple_auth import create_simple_auth_middleware
from middleware.simple_security import create_simple_security_middleware
from middleware.simple_audit import create_simple_audit_middleware
from crud import UserCRUD
from schemas import UserCreate, UserRoleEnum
from database import SessionLocal, engine, Base, get_db

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("应用启动中...")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")
    
    # 创建上传目录
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    logger.info("目录创建完成")
    
    # 初始化管理员用户
    try:
        db = SessionLocal()
        user_crud = UserCRUD()
        admin_user = user_crud.get_user_by_username(db, "admin")
        if not admin_user:
            logger.info("创建默认管理员账户...")
            admin_data = UserCreate(
                username="admin",
                password="admin123",
                real_name="系统管理员",
                role=UserRoleEnum.admin
            )
            user_crud.create_user(db, admin_data)
            logger.info("默认管理员账户创建成功")
        db.close()
    except Exception as e:
        logger.error(f"创建默认管理员失败: {e}")
    
    yield
    
    # 关闭时执行
    logger.info("应用关闭中...")

# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="体育教学辅助系统API",
    docs_url="/docs" if settings.debug else None,  # 生产环境隐藏文档
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan
)

# 信任主机中间件（安全）
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=settings.allowed_hosts
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# V2认证集成中间件
try:
    app.add_middleware(create_simple_auth_middleware())
    logger.info("V2认证中间件已加载")
except Exception as e:
    logger.error(f"V2认证中间件加载失败: {e}")

# 审计日志中间件
try:
    app.add_middleware(create_simple_audit_middleware())
    logger.info("审计日志中间件已加载")
except Exception as e:
    logger.error(f"审计日志中间件加载失败: {e}")

# 安全中间件
try:
    app.add_middleware(create_simple_security_middleware())
    logger.info("安全中间件已加载")
except Exception as e:
    logger.error(f"安全中间件加载失败: {e}")

# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # 记录请求
    logger.info(f"请求开始: {request.method} {request.url}")
    
    response = await call_next(request)
    
    # 记录响应
    process_time = time.time() - start_time
    logger.info(
        f"请求完成: {request.method} {request.url} - "
        f"状态码: {response.status_code} - "
        f"耗时: {process_time:.4f}s"
    )
    
    # 添加响应头
    response.headers["X-Process-Time"] = str(process_time)
    return response

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"全局异常: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "内部服务器错误",
            "message": "服务暂时不可用，请稍后重试" if not settings.debug else str(exc)
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail, # 标准FastAPI格式
            "error": exc.detail,  # 兼容当前自定义格式
            "status_code": exc.status_code
        }
    )

# 静态文件服务
if os.path.exists(settings.upload_dir):
    app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# 注册主路由（原v2路由，现为正式版）
app.include_router(v2_router)
app.include_router(dashboard.router, prefix="/api/sports/dashboard", tags=["赛事指挥舱"]) # Register dashboard
app.include_router(class_match_router, prefix="/api/sports", tags=["独立班级赛"]) # Register class match

# 注册国家标准路由
app.include_router(national_standards.router, tags=["国家标准"])

# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查数据库连接
        from sqlalchemy import text
        db = next(get_db())
        db.execute(text("SELECT 1"))
        db.close()
        
        return {
            "status": "healthy",
            "version": settings.app_version,
            "environment": settings.environment,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=503, detail="服务不可用")

# 系统信息端点（仅调试模式）
@app.get("/info")
async def system_info():
    """系统信息"""
    if not settings.debug:
        raise HTTPException(status_code=404, detail="Not found")
    
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "debug": settings.debug,
        "database_url": settings.database_url.split("@")[-1] if "@" in settings.database_url else "sqlite",
        "cors_origins": settings.cors_origins
    }

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "体育教学辅助系统API",
        "version": settings.app_version,
        "docs": "/docs" if settings.debug else "文档已在生产环境中禁用",
        "api_version": "v2",
        "status": "running"
    }

# V2认证调试端点
@app.post("/debug-v2-auth")
async def debug_v2_auth(user_credentials: dict, db: Session = Depends(get_db)):
    """V2认证调试端点 - 用于调试认证问题"""
    try:
        username = user_credentials.get('username')
        password = user_credentials.get('password')
        
        if not username or not password:
            return {"error": "缺少用户名或密码", "step": "validation"}
        
        # 查找用户
        user_crud = UserCRUD()
        user = user_crud.get_user_by_username(db, username)
        if not user:
            return {"error": "用户不存在", "step": "find_user"}
        
        # 验证密码
        from auth import AuthService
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

# V1 API重定向提示（帮助从V1迁移到V2）
@app.get("/api/v1/{path:path}")
async def v1_get_redirect_notice(path: str):
    """V1 API重定向提示 - GET"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: /api/v1/{path}",
        "v2_docs": "/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410
    }

@app.post("/api/v1/{path:path}")
async def v1_post_redirect_notice(path: str):
    """V1 API重定向提示 - POST"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: POST /api/v1/{path}",
        "v2_docs": "/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410
    }

@app.put("/api/v1/{path:path}")
async def v1_put_redirect_notice(path: str):
    """V1 API重定向提示 - PUT"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: PUT /api/v1/{path}",
        "v2_docs": "/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410
    }

@app.delete("/api/v1/{path:path}")
async def v1_delete_redirect_notice(path: str):
    """V1 API重定向提示 - DELETE"""
    return {
        "error": "V1 API已废弃",
        "message": f"请使用V2 API替代。访问的V1路径: DELETE /api/v1/{path}",
        "v2_docs": "/docs",
        "migration_guide": "请查看API文档了解V2端点",
        "status_code": 410
    }

if __name__ == "__main__":
    # 打印启动信息
    print("=" * 70)
    print("🚀 体育教学辅助系统 - 统一服务器")
    print("=" * 70)
    print(f"🌐 服务器地址: http://localhost:8000")
    print(f"📚 API文档: http://localhost:8000/docs")
    print(f"❤️  健康检查: http://localhost:8000/health")
    print(f"ℹ️  系统信息: http://localhost:8000/info")
    print("")
    print("📋 可用API:")
    print("  🔐 认证管理: /api/auth/*")
    print("  🎓 学生管理: /api/academic/students/*")
    print("  🏫 班级管理: /api/academic/classes/*")
    print("  📅 学年管理: /api/academic-year/*")
    print("  🏃 体测系统: /api/sports/tests/*")
    print("  🏆 运动会: /api/sports/meets/*")
    print("  📊 数据同步: /api/sports/data-sync/*")
    print("  ⚙️  系统管理: /api/admin/*")
    print("  📋 国家标准: /api/national-standards/*")
    print("")
    print("🔑 默认登录信息:")
    print("  用户名: admin")
    print("  密码: admin123")
    print("")
    print("⚠️  注意: V1 API已废弃，请使用V2 API")
    print("按 Ctrl+C 停止服务器")
    print("=" * 70)
    print("")
    
    # 开发环境启动配置
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,  # 统一使用8000端口
        reload=settings.debug,
        workers=1 if settings.debug else 4,
        log_level=settings.log_level.lower()
    )