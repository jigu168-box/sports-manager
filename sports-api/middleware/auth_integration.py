#!/usr/bin/env python3
"""
V2认证集成中间件
为体育系统提供统一的认证和权限控制
"""

from typing import Optional, List, Dict, Any
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware
import logging

from database import get_db
from auth import (
    get_current_user_from_token, 
    PermissionType, 
    has_permission,
    check_resource_access
)

# 配置日志
logger = logging.getLogger(__name__)

class V2AuthIntegrationMiddleware(BaseHTTPMiddleware):
    """V2认证集成中间件"""
    
    def __init__(self, app):
        super().__init__(app)
        
        # 需要认证的路径模式
        self.protected_paths = [
            "/api/sports/tests",
            "/api/sports/data-sync",
            "/api/sports/schedules",
            "/api/sports/results",
            "/api/admin",
            "/api/academic"
        ]
        
        # 公开访问的路径（不需要认证）
        self.public_paths = [
            "/api/auth/login",
            "/api/auth/register",
            "/api/",
            "/api/sports/tests/health",
            "/api/sports/tests/debug/info",
            "/api/admin/system/academic-year",  # 公开的学年查询接口
            "/docs",
            "/openapi.json",
            "/favicon.ico"
        ]
        
        # 路径权限映射
        self.path_permissions = {
            # 体测管理权限
            "POST /api/sports/tests/": PermissionType.PHYSICAL_TEST_CREATE,
            "PUT /api/sports/tests/": PermissionType.PHYSICAL_TEST_UPDATE,
            "DELETE /api/sports/tests/": PermissionType.PHYSICAL_TEST_DELETE,
            "POST /api/sports/tests/batch-import": PermissionType.PHYSICAL_TEST_CREATE,
            "PUT /api/sports/tests/approve": PermissionType.PHYSICAL_TEST_APPROVE,
            "GET /api/sports/tests/export": PermissionType.PHYSICAL_TEST_EXPORT,
            "POST /api/sports/tests/records/batch-update": PermissionType.PHYSICAL_TEST_UPDATE,
            "DELETE /api/sports/tests/records/batch": PermissionType.PHYSICAL_TEST_DELETE,
            
            # 管理员权限
            "POST /api/admin/users/": PermissionType.USER_MANAGE,
            "PUT /api/admin/users/": PermissionType.USER_MANAGE,
            "DELETE /api/admin/users/": PermissionType.USER_MANAGE,
            "GET /api/admin/system/": PermissionType.SYSTEM_ADMIN,
            "POST /api/admin/system/": PermissionType.SYSTEM_ADMIN,
            "PUT /api/admin/system/": PermissionType.SYSTEM_CONFIG,
            
            # 学术管理权限
            "POST /api/academic/students/": PermissionType.STUDENT_CREATE,
            "PUT /api/academic/students/": PermissionType.STUDENT_UPDATE,
            "DELETE /api/academic/students/": PermissionType.STUDENT_DELETE,
            "POST /api/academic/classes/": PermissionType.CLASS_CREATE,
            "PUT /api/academic/classes/": PermissionType.CLASS_UPDATE,
            "DELETE /api/academic/classes/": PermissionType.CLASS_DELETE,
        }
    
    def is_public_path(self, path: str) -> bool:
        """检查是否为公开路径"""
        for public_path in self.public_paths:
            if path.startswith(public_path):
                return True
        return False
    
    def needs_authentication(self, path: str) -> bool:
        """检查路径是否需要认证"""
        if self.is_public_path(path):
            return False
        
        for protected_path in self.protected_paths:
            if path.startswith(protected_path):
                return True
        
        return False
    
    def get_required_permission(self, method: str, path: str) -> Optional[PermissionType]:
        """获取路径所需的权限"""
        operation_key = f"{method} {path}"
        
        # 精确匹配
        if operation_key in self.path_permissions:
            return self.path_permissions[operation_key]
        
        # 模式匹配（处理带参数的路径）
        for pattern, permission in self.path_permissions.items():
            pattern_method, pattern_path = pattern.split(" ", 1)
            if method == pattern_method:
                # 简单的路径匹配
                if pattern_path.endswith("/") and path.startswith(pattern_path):
                    return permission
                elif "/" in pattern_path and path.startswith(pattern_path.split("/")[0]):
                    return permission
        
        # 默认权限检查
        if path.startswith("/api/sports/tests"):
            if method in ["GET"]:
                return PermissionType.PHYSICAL_TEST_READ
            elif method in ["POST"]:
                return PermissionType.PHYSICAL_TEST_CREATE
            elif method in ["PUT", "PATCH"]:
                return PermissionType.PHYSICAL_TEST_UPDATE
            elif method in ["DELETE"]:
                return PermissionType.PHYSICAL_TEST_DELETE
        
        return None
    
    async def authenticate_request(self, request: Request) -> Optional[Any]:
        """认证请求"""
        try:
            # 获取Authorization头部
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return None
            
            # 提取token
            token = auth_header.split(" ")[1]
            credentials = HTTPAuthorizationCredentials(
                scheme="Bearer",
                credentials=token
            )
            
            # 获取数据库会话
            db = next(get_db())
            try:
                # 验证用户
                user = get_current_user_from_token(credentials, db)
                return user
            finally:
                db.close()
                
        except HTTPException:
            return None
        except Exception as e:
            logger.error(f"认证过程中发生错误: {str(e)}")
            return None
    
    def check_permission(self, user: Any, permission: PermissionType) -> bool:
        """检查用户权限"""
        if not user or not permission:
            return False
        
        return has_permission(user, permission)
    
    async def dispatch(self, request: Request, call_next):
        """中间件主处理函数"""
        path = request.url.path
        method = request.method
        
        # 允许所有 OPTIONS 请求通过（CORS 预检）
        if method == "OPTIONS":
            return await call_next(request)
        
        # 检查是否需要认证
        if not self.needs_authentication(path):
            return await call_next(request)
        
        # 执行认证
        user = await self.authenticate_request(request)
        if not user:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "未认证或认证已过期",
                    "message": "请提供有效的访问令牌"
                },
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # 将用户信息存储到请求状态中
        request.state.user = user
        request.state.user_id = user.id
        request.state.username = user.username
        request.state.user_role = user.role
        
        # 检查权限
        required_permission = self.get_required_permission(method, path)
        if required_permission and not self.check_permission(user, required_permission):
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={
                    "error": "权限不足",
                    "message": f"需要权限: {required_permission.value}"
                }
            )
        
        # 记录认证成功的日志
        logger.info(f"用户 {user.username} (ID: {user.id}) 访问 {method} {path}")
        
        # 继续处理请求
        response = await call_next(request)
        
        return response

def create_v2_auth_integration_middleware():
    """创建V2认证集成中间件"""
    return V2AuthIntegrationMiddleware

# 依赖注入函数，用于路由中获取当前用户
def get_current_authenticated_user(request: Request) -> Any:
    """从请求状态中获取已认证的用户"""
    if not hasattr(request.state, "user") or not request.state.user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未认证"
        )
    return request.state.user

def require_authenticated_user():
    """依赖注入：要求已认证用户"""
    def dependency(request: Request):
        return get_current_authenticated_user(request)
    return Depends(dependency)

def require_specific_permission(permission: PermissionType):
    """依赖注入：要求特定权限"""
    def dependency(request: Request):
        user = get_current_authenticated_user(request)
        if not has_permission(user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足，需要权限: {permission.value}"
            )
        return user
    return Depends(dependency)

def require_admin_permission():
    """依赖注入：要求管理员权限"""
    return require_specific_permission(PermissionType.SYSTEM_ADMIN)

def require_teacher_or_admin():
    """依赖注入：要求教师或管理员权限"""
    def dependency(request: Request):
        user = get_current_authenticated_user(request)
        user_role = user.role.value if hasattr(user.role, 'value') else str(user.role)
        
        if user_role not in ["teacher", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要教师或管理员权限"
            )
        return user
    return Depends(dependency)