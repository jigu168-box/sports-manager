# API 路由主入口

from fastapi import APIRouter

# 导入各模块路由
from .auth.auth import router as auth_router
from .auth.sessions import router as auth_sessions_router
from .auth.profile import router as auth_profile_router
from .admin.users import router as admin_users_router
from .admin.system import router as admin_system_router
from .admin.school import router as admin_school_router
from .academic.students import router as academic_students_router
from .academic.classes import router as academic_classes_router
from .sports import router as sports_router
from .academic_year_simple import router as academic_year_router
from .academic_year_promotion import router as academic_year_promotion_router
from .api_standards import router as api_standards_router

# 创建主路由器
v2_router = APIRouter(prefix="/api")

# 注册认证模块路由
v2_router.include_router(
    auth_router, 
    prefix="/auth", 
    tags=["认证"]
)

# 注册认证会话管理路由
v2_router.include_router(
    auth_sessions_router, 
    prefix="/auth", 
    tags=["认证-会话管理"]
)

# 注册认证个人资料路由
v2_router.include_router(
    auth_profile_router, 
    prefix="/auth", 
    tags=["认证-个人资料"]
)

# 注册管理员模块路由
v2_router.include_router(
    admin_users_router, 
    prefix="/admin/users", 
    tags=["管理员-用户管理"]
)

v2_router.include_router(
    admin_system_router, 
    prefix="/admin/system", 
    tags=["管理员-系统管理"]
)

# 注册学校信息管理路由
v2_router.include_router(
    admin_school_router, 
    prefix="/school", 
    tags=["管理员-学校信息"]
)

# 注册学术管理模块路由
v2_router.include_router(
    academic_students_router, 
    prefix="/academic/students", 
    tags=["学术-学生管理"]
)

v2_router.include_router(
    academic_classes_router, 
    prefix="/academic/classes", 
    tags=["学术-班级管理"]
)

# 注册学年管理模块路由
v2_router.include_router(
    academic_year_router, 
    prefix="/academic-year", 
    tags=["学术-学年管理"]
)

# 注册学年升级管理路由
v2_router.include_router(
    academic_year_promotion_router
    # prefix已在router定义中设置
)

# 注册体育管理模块路由（包含体测和数据同步）
v2_router.include_router(
    sports_router, 
    prefix="/sports", 
    tags=["体育管理"]
)

# 注册标准化API接口路由
v2_router.include_router(
    api_standards_router, 
    prefix="/api-standards", 
    tags=["API标准化"]
)

# API版本信息端点
@v2_router.get("/")
async def api_info():
    """API版本信息"""
    return {
        "version": "2.0.0",
        "message": "体育教学辅助系统 API v2",
        "features": [
            "重新设计的路由结构",
            "按业务模块分类",
            "更清晰的权限控制",
            "改进的错误处理",
            "V2系统数据同步",
            "学年管理集成",
            "体育系统完整实现"
        ],
        "modules": {
            "auth": "认证模块 - 登录、注册、令牌管理、会话管理",
            "admin": "管理员模块 - 用户管理、系统管理",
            "academic": "学术管理模块 - 学生管理、班级管理、学年管理",
            "sports": "体育管理模块 - 体测管理、运动会系统、数据同步、系统集成"
        },
        "endpoints": {
            "auth": [
                "POST /api/v2/auth/login",
                "POST /api/v2/auth/register",
                "POST /api/v2/auth/logout",
                "POST /api/v2/auth/refresh",
                "GET /api/v2/auth/me",
                "PUT /api/v2/auth/me",
                "POST /api/v2/auth/change-password",
                "GET /api/v2/auth/profile",
                "PUT /api/v2/auth/profile",
                "POST /api/v2/auth/profile/avatar",
                "GET /api/v2/auth/settings",
                "PUT /api/v2/auth/settings",
                "GET /api/v2/auth/login-history",
                "POST /api/v2/auth/sessions",
                "GET /api/v2/auth/sessions/current",
                "POST /api/v2/auth/sessions/refresh",
                "DELETE /api/v2/auth/sessions/current",
                "GET /api/v2/auth/sessions/user",
                "DELETE /api/v2/auth/sessions/user/all",
                "GET /api/v2/auth/sessions/validate/{session_id}",
                "GET /api/v2/auth/sessions/stats",
                "POST /api/v2/auth/sessions/cleanup",
                "GET /api/v2/auth/sessions/health"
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
                "POST /api/v2/academic/classes/",
                "GET /api/v2/academic-year/current",
                "PUT /api/v2/academic-year/current",
                "GET /api/v2/academic-year/options"
            ],
            "sports": [
                "GET /api/v2/sports/tests/",
                "POST /api/v2/sports/tests/",
                "GET /api/v2/sports/tests/statistics/summary",
                "GET /api/v2/sports/data-sync/status",
                "POST /api/v2/sports/data-sync/sync-all",
                "GET /api/v2/sports/data-sync/integration/academic-years",
                "GET /api/v2/sports/data-sync/integration/students",
                "GET /api/v2/sports/data-sync/integration/classes",
                "GET /api/v2/sports/meets/",
                "POST /api/v2/sports/meets/",
                "GET /api/v2/sports/meets/{meet_id}",
                "PUT /api/v2/sports/meets/{meet_id}",
                "DELETE /api/v2/sports/meets/{meet_id}",
                "GET /api/v2/sports/registrations/",
                "POST /api/v2/sports/registrations/",
                "GET /api/v2/sports/schedules/",
                "POST /api/v2/sports/schedules/",
                "GET /api/v2/sports/results/",
                "POST /api/v2/sports/results/",
                "GET /api/v2/sports/reports/sports-meet/{meet_id}/report",
                "GET /api/v2/sports/reports/sports-meet/{meet_id}/certificates",
                "GET /api/v2/sports/reports/sports-meet/{meet_id}/export",
                "GET /api/v2/sports/reports/statistics/overview"
            ]
        }
    }