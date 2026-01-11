# API v2 路由主入口
# 新的分类结构：认证、管理员、学术、体育

from fastapi import APIRouter

# 导入各模块路由
from .auth.auth import router as auth_router
from .admin.users import router as admin_users_router
from .admin.system import router as admin_system_router
from .academic.students import router as academic_students_router
from .academic.classes import router as academic_classes_router
from .sports.tests import router as sports_tests_router

# 创建v2主路由器
v2_router = APIRouter(prefix="/api/v2")

# 注册认证模块路由
v2_router.include_router(
    auth_router, 
    prefix="/auth", 
    tags=["v2-认证"]
)

# 注册管理员模块路由
v2_router.include_router(
    admin_users_router, 
    prefix="/admin/users", 
    tags=["v2-管理员-用户管理"]
)

v2_router.include_router(
    admin_system_router, 
    prefix="/admin/system", 
    tags=["v2-管理员-系统管理"]
)

# 注册学术管理模块路由
v2_router.include_router(
    academic_students_router, 
    prefix="/academic/students", 
    tags=["v2-学术-学生管理"]
)

v2_router.include_router(
    academic_classes_router, 
    prefix="/academic/classes", 
    tags=["v2-学术-班级管理"]
)

# 注册体育管理模块路由
v2_router.include_router(
    sports_tests_router, 
    prefix="/sports/tests", 
    tags=["v2-体育-体测管理"]
)

# v2版本信息端点
@v2_router.get("/")
async def v2_info():
    """API v2版本信息"""
    return {
        "version": "2.0.0",
        "message": "体育教学辅助系统 API v2",
        "features": [
            "重新设计的路由结构",
            "按业务模块分类",
            "更清晰的权限控制",
            "改进的错误处理"
        ],
        "modules": {
            "auth": "认证模块 - 登录、注册、令牌管理",
            "admin": "管理员模块 - 用户管理、系统管理",
            "academic": "学术管理模块 - 学生管理、班级管理",
            "sports": "体育管理模块 - 体测管理、成绩管理"
        },
        "endpoints": {
            "auth": [
                "POST /api/v2/auth/login",
                "POST /api/v2/auth/register",
                "POST /api/v2/auth/logout",
                "POST /api/v2/auth/refresh",
                "GET /api/v2/auth/me",
                "PUT /api/v2/auth/me",
                "POST /api/v2/auth/change-password"
            ],
            "admin": [
                "GET /api/v2/admin/users/",
                "POST /api/v2/admin/users/",
                "PUT /api/v2/admin/users/{user_id}",
                "DELETE /api/v2/admin/users/{user_id}",
                "GET /api/v2/admin/system/info",
                "GET /api/v2/admin/system/health"
            ],
            "academic": [
                "GET /api/v2/academic/students/",
                "POST /api/v2/academic/students/",
                "GET /api/v2/academic/classes/",
                "POST /api/v2/academic/classes/"
            ],
            "sports": [
                "GET /api/v2/sports/tests/",
                "POST /api/v2/sports/tests/",
                "GET /api/v2/sports/tests/statistics/summary"
            ]
        }
    }