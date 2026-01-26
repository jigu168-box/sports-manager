#!/usr/bin/env python3
"""
简化的安全中间件
添加基本的安全头部和保护
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logger = logging.getLogger(__name__)

class SimpleSecurityMiddleware(BaseHTTPMiddleware):
    """简化的安全中间件"""
    
    def __init__(self, app):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        """中间件处理"""
        # 处理请求
        response = await call_next(request)
        
        # 添加安全头部
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # 为开发环境放宽CSP策略，允许Swagger UI资源
        if request.url.path.startswith("/docs") or request.url.path.startswith("/redoc"):
            # 允许Swagger UI和ReDoc需要的外部资源
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
                "img-src 'self' data: https://fastapi.tiangolo.com; "
                "font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com"
            )
        else:
            # 其他页面使用通用的安全配置
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline'; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "img-src 'self' data: https:; "
                "font-src 'self' data: https://fonts.gstatic.com"
            )
        
        return response

def create_simple_security_middleware():
    """创建简化安全中间件"""
    return SimpleSecurityMiddleware