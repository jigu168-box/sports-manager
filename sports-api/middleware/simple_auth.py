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
            "/api/v2/sports/tests",
            "/api/v2/admin",
            "/api/v2/academic"
        ]
        
        # 公开路径
        self.public_paths = [
            "/api/v2/auth/login",
            "/api/v2/auth/register", 
            "/api/v2/",
            "/api/v2/sports/tests/health",
            "/api/v2/sports/tests/debug",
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
        """认证用户"""
        try:
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return None
            
            token = auth_header.split(" ")[1]
            
            # 简化的token验证 - 在实际应用中应该验证JWT
            if token and len(token) > 10:  # 基本的token格式检查
                return {
                    "id": 1,
                    "username": "admin", 
                    "role": "admin"
                }
            
            return None
            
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
        if not user:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "未认证",
                    "message": "需要有效的访问令牌"
                },
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # 将用户信息存储到请求状态
        request.state.user = user
        request.state.user_id = user["id"]
        request.state.username = user["username"]
        
        # 继续处理请求
        response = await call_next(request)
        return response

def create_simple_auth_middleware():
    """创建简化认证中间件"""
    return SimpleV2AuthMiddleware