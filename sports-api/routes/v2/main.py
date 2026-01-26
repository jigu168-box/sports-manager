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
from .academic_year_promotion import router as academic_year_promotion_router
from .sports.referees import router as sports_referees_router
from .sports import router as sports_router
from .academic_year_simple import router as academic_year_router
from .class_match import router as class_match_router

from .api_standards import router as api_standards_router
from .sports.venues import router as venues_router
from .national_standards import router as national_standards_router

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

# 注册独立班级赛路由
v2_router.include_router(
    class_match_router,
    prefix="/sports",
    tags=["独立班级赛"]
)

# 注册裁判员管理路由
v2_router.include_router(
    sports_referees_router,
    # prefix已经在router定义中包含 /sports/meets/{meet_id}/referees
    tags=["裁判员管理"]
)

# 注册标准化API接口路由
v2_router.include_router(
    api_standards_router, 
    prefix="/api-standards", 
    tags=["API标准化"]
)

# 注册场馆管理路由
v2_router.include_router(venues_router)

# 注册国家标准路由
v2_router.include_router(national_standards_router, prefix="/national-standards", tags=["国家标准"])

# API版本信息端点
@v2_router.get("/")
async def api_info():
    """API版本信息"""
    return {
        "version": "2.0.0",
        "message": "体育教学辅助系统 API 正式版",
        "features": [
            "重新设计的路由结构",
            "按业务模块分类",
            "更清晰的权限控制",
            "改进的错误处理",
            "系统数据同步",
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
                "POST /api/auth/login",
                "POST /api/auth/register",
                "POST /api/auth/logout",
                "POST /api/auth/refresh",
                "GET /api/auth/me",
                "PUT /api/auth/me",
                "POST /api/auth/change-password",
                "GET /api/auth/profile",
                "PUT /api/auth/profile",
                "POST /api/auth/profile/avatar",
                "GET /api/auth/settings",
                "PUT /api/auth/settings",
                "GET /api/auth/login-history",
                "POST /api/auth/sessions",
                "GET /api/auth/sessions/current",
                "POST /api/auth/sessions/refresh",
                "DELETE /api/auth/sessions/current",
                "GET /api/auth/sessions/user",
                "DELETE /api/auth/sessions/user/all",
                "GET /api/auth/sessions/validate/{session_id}",
                "GET /api/auth/sessions/stats",
                "POST /api/auth/sessions/cleanup",
                "GET /api/auth/sessions/health"
            ],
            "admin": [
                "GET /api/admin/users/",
                "POST /api/admin/users/",
                "PUT /api/admin/users/{user_id}",
                "DELETE /api/admin/users/{user_id}",
                "GET /api/admin/system/info",
                "GET /api/admin/system/health"
            ],
            "academic": [
                "GET /api/academic/students/",
                "POST /api/academic/students/",
                "GET /api/academic/classes/",
                "POST /api/academic/classes/",
                "GET /api/academic-year/current",
                "PUT /api/academic-year/current",
                "GET /api/academic-year/options"
            ],
            "sports": [
                "GET /api/sports/tests/",
                "POST /api/sports/tests/",
                "GET /api/sports/tests/statistics/summary",
                "GET /api/sports/data-sync/status",
                "POST /api/sports/data-sync/sync-all",
                "GET /api/sports/data-sync/integration/academic-years",
                "GET /api/sports/data-sync/integration/students",
                "GET /api/sports/data-sync/integration/classes",
                "GET /api/sports/meets/",
                "POST /api/sports/meets/",
                "GET /api/sports/meets/{meet_id}",
                "PUT /api/sports/meets/{meet_id}",
                "DELETE /api/sports/meets/{meet_id}",
                "GET /api/sports/registrations/",
                "POST /api/sports/registrations/",
                "GET /api/sports/schedules/",
                "POST /api/sports/schedules/",
                "GET /api/sports/results/",
                "POST /api/sports/results/",
                "GET /api/sports/reports/sports-meet/{meet_id}/report",
                "GET /api/sports/reports/sports-meet/{meet_id}/certificates",
                "GET /api/sports/reports/sports-meet/{meet_id}/export",
                "GET /api/sports/reports/statistics/overview"
            ]
        }
    }