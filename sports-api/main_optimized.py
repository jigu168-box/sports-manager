"""
体育教学辅助网站 - 优化的主应用入口
Performance Optimized Version
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import time

from config import settings
from database import engine, Base, get_db
from routes import auth, users, students, classes
from routes.v2.main import v2_router

# 导入性能优化组件
try:
    from cache_system import CacheMiddleware, cache
    from async_processing import task_manager
    PERFORMANCE_FEATURES_AVAILABLE = True
except ImportError:
    PERFORMANCE_FEATURES_AVAILABLE = False
    print("⚠️ 性能优化组件未找到，使用基础配置")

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
    logger.info("目录创建完成")
    
    # 初始化缓存系统
    if PERFORMANCE_FEATURES_AVAILABLE:
        logger.info("性能优化功能已启用")
    
    yield
    
    # 关闭时执行
    logger.info("应用关闭中...")
    
    # 清理任务管理器
    if PERFORMANCE_FEATURES_AVAILABLE:
        task_manager.cleanup_completed_tasks()

# 创建FastAPI应用 - 性能优化配置
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="体育教学辅助系统API - 性能优化版",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
    # 性能优化配置
    generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}" if route.tags else route.name,
)

# 性能优化中间件

# 1. GZip压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 2. 缓存中间件
if PERFORMANCE_FEATURES_AVAILABLE:
    app.add_middleware(CacheMiddleware, default_ttl=60)

# 3. 信任主机中间件
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=settings.allowed_hosts
)

# 4. CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# 5. 性能监控中间件
@app.middleware("http")
async def performance_monitoring_middleware(request: Request, call_next):
    start_time = time.time()
    
    # 记录请求开始
    if settings.debug:
        logger.info(f"请求开始: {request.method} {request.url}")
    
    response = await call_next(request)
    
    # 计算处理时间
    process_time = time.time() - start_time
    
    # 添加性能头
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Timestamp"] = str(int(time.time()))
    
    # 记录慢请求
    if process_time > 1.0:  # 超过1秒的请求
        logger.warning(
            f"慢请求: {request.method} {request.url} - "
            f"耗时: {process_time:.4f}s"
        )
    elif settings.debug:
        logger.info(
            f"请求完成: {request.method} {request.url} - "
            f"状态码: {response.status_code} - "
            f"耗时: {process_time:.4f}s"
        )
    
    return response

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"全局异常: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "内部服务器错误",
            "message": "服务暂时不可用，请稍后重试" if not settings.debug else str(exc),
            "timestamp": int(time.time())
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": int(time.time())
        }
    )

# 静态文件服务
if os.path.exists(settings.upload_dir):
    app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["v1-认证"])
app.include_router(users.router, prefix="/api/v1/users", tags=["v1-用户管理"])
app.include_router(students.router, prefix="/api/v1/students", tags=["v1-学生管理"])
app.include_router(classes.router, prefix="/api/v1/classes", tags=["v1-班级管理"])
app.include_router(v2_router)

# 性能监控端点
@app.get("/performance/stats")
async def performance_stats():
    """性能统计"""
    stats = {}
    
    if PERFORMANCE_FEATURES_AVAILABLE:
        stats["cache"] = cache.get_stats()
        stats["tasks"] = task_manager.get_stats()
    
    stats["system"] = {
        "version": settings.app_version,
        "environment": settings.environment,
        "debug": settings.debug,
        "performance_features": PERFORMANCE_FEATURES_AVAILABLE
    }
    
    return stats

# 健康检查端点 - 优化版
@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查数据库连接
        db = next(get_db())
        start_time = time.time()
        db.execute("SELECT 1")
        db_time = time.time() - start_time
        db.close()
        
        health_data = {
            "status": "healthy",
            "version": settings.app_version,
            "environment": settings.environment,
            "timestamp": time.time(),
            "database": {
                "status": "connected",
                "response_time": round(db_time * 1000, 2)  # 毫秒
            }
        }
        
        # 添加性能统计
        if PERFORMANCE_FEATURES_AVAILABLE:
            health_data["performance"] = {
                "cache_enabled": True,
                "async_processing": True,
                "cache_stats": cache.get_stats()
            }
        
        return health_data
        
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=503, detail="服务不可用")

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "体育教学辅助系统API - 性能优化版",
        "version": settings.app_version,
        "performance_optimized": PERFORMANCE_FEATURES_AVAILABLE,
        "docs": "/docs" if settings.debug else "文档已在生产环境中禁用"
    }

if __name__ == "__main__":
    # 性能优化的启动配置
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,  # 使用8002端口避免冲突
        reload=settings.debug,
        workers=1 if settings.debug else 4,
        log_level=settings.log_level.lower(),
        # 性能优化配置
        loop="uvloop" if not settings.debug else "asyncio",
        http="httptools" if not settings.debug else "h11",
        access_log=settings.debug,
        use_colors=True
    )
