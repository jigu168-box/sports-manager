#!/usr/bin/env python3
"""
简化的V2认证中间件
用于体育系统的认证和权限控制
"""

from typing import Optional
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)

class SimpleV2AuthMiddleware(BaseHTTPMiddleware):
    """简化的V2认证中间件"""
    
    def __init__(self, app):
        super().__init__(app)
        
        # 需要认证的路径
        self.protected_paths = [
            "/api/sports/tests",
            "/api/sports/meets",
            "/api/sports/registrations",
            # "/api/sports/schedules",
            "/api/sports/results",
            "/api/admin",
            "/api/academic"
        ]
        
        # 公开路径
        self.public_paths = [
            "/api/auth/login",
            "/api/auth/register", 
            "/api/",
            "/api/sports/tests/health",
            "/api/sports/tests/debug",
            "/health",
            "/docs",
            "/openapi.json"
        ]
    
    def needs_auth(self, path: str) -> bool:
        """检查路径是否需要认证"""
        # 检查公开路径
        for public_path in self.public_paths:
            if path.startswith(public_path):
                return False
        
        # 检查受保护路径
        for protected_path in self.protected_paths:
            if path.startswith(protected_path):
                return True
        
        return False
    
    async def authenticate_user(self, request: Request) -> Optional[dict]:
        """认证用户 - 使用JWT验证"""
        try:
            auth_header = request.headers.get("Authorization")
            # 调试：打印所有headers
            logger.info(f"收到请求: {request.method} {request.url.path}")
            logger.info(f"Authorization头: {auth_header[:50] if auth_header else '无'}...")
            
            if not auth_header or not auth_header.startswith("Bearer "):
                logger.debug(f"无Authorization头部: {request.url.path}")
                return None
            
            token = auth_header.split(" ")[1]
            
            # 使用真正的JWT验证
            from auth import AuthService
            payload = AuthService.verify_token(token)
            if not payload:
                logger.warning(f"JWT验证失败: {request.url.path}")
                return None
            
            # 从payload中提取用户信息
            user_id = payload.get("sub")
            username = payload.get("username", "unknown")
            role = payload.get("role", "user")
            
            if not user_id:
                logger.warning(f"Token中缺少用户ID: {request.url.path}")
                return None
            
            logger.debug(f"认证成功: user_id={user_id}, username={username}")
            return {
                "id": int(user_id),
                "username": username, 
                "role": role
            }
            
        except Exception as e:
            logger.error(f"认证失败: {e}")
            return None
    
    async def dispatch(self, request: Request, call_next):
        """中间件处理"""
        path = request.url.path
        
        # 检查是否需要认证
        if not self.needs_auth(path):
            return await call_next(request)
        
        # 执行认证
        user = await self.authenticate_user(request)
        if user:
            # 将用户信息存储到请求状态
            request.state.user = user
            request.state.user_id = user["id"]
            request.state.username = user["username"]
        else:
            # 即使认证失败，也让请求继续到路由层
            # 路由层会进行自己的认证检查
            logger.debug(f"中间件认证失败，继续到路由层: {path}")
        
        # 继续处理请求
        response = await call_next(request)
        return response

def create_simple_auth_middleware():
    """创建简化认证中间件"""
    return SimpleV2AuthMiddleware
