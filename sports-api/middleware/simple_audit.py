#!/usr/bin/env python3
"""
简化的审计日志中间件
记录关键操作
"""

import json
import time
from datetime import datetime
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import os

# 确保logs目录存在
os.makedirs("logs", exist_ok=True)

# 配置审计日志
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)

# 创建文件处理器
if not audit_logger.handlers:
    audit_handler = logging.FileHandler("logs/audit.log", encoding='utf-8')
    audit_formatter = logging.Formatter(
        '%(asctime)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    audit_handler.setFormatter(audit_formatter)
    audit_logger.addHandler(audit_handler)

class SimpleAuditMiddleware(BaseHTTPMiddleware):
    """简化的审计日志中间件"""
    
    def __init__(self, app):
        super().__init__(app)
        
        # 需要审计的操作
        self.audit_operations = [
            "POST /api/v2/auth/login",
            "POST /api/v2/sports/tests/",
            "PUT /api/v2/sports/tests/",
            "DELETE /api/v2/sports/tests/",
            "POST /api/v2/admin/users/",
            "PUT /api/v2/admin/users/",
            "DELETE /api/v2/admin/users/"
        ]
    
    def should_audit(self, method: str, path: str) -> bool:
        """检查是否需要审计"""
        operation = f"{method} {path}"
        
        # 精确匹配
        if operation in self.audit_operations:
            return True
        
        # 模式匹配
        for audit_op in self.audit_operations:
            if audit_op.endswith("/") and operation.startswith(audit_op):
                return True
        
        return False
    
    def get_client_ip(self, request: Request) -> str:
        """获取客户端IP"""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    async def dispatch(self, request: Request, call_next):
        """中间件处理"""
        start_time = time.time()
        method = request.method
        path = request.url.path
        
        # 检查是否需要审计
        if not self.should_audit(method, path):
            return await call_next(request)
        
        # 处理请求
        response = await call_next(request)
        
        # 记录审计日志
        try:
            duration = round((time.time() - start_time) * 1000, 2)
            client_ip = self.get_client_ip(request)
            
            # 获取用户信息
            user_info = "anonymous"
            if hasattr(request.state, "username"):
                user_info = request.state.username
            
            audit_record = {
                "timestamp": datetime.now().isoformat(),
                "operation": f"{method} {path}",
                "client_ip": client_ip,
                "user": user_info,
                "status_code": response.status_code,
                "duration_ms": duration,
                "success": 200 <= response.status_code < 400
            }
            
            audit_logger.info(json.dumps(audit_record, ensure_ascii=False))
            
        except Exception as e:
            # 审计日志失败不应影响正常请求
            logging.error(f"审计日志记录失败: {e}")
        
        return response

def create_simple_audit_middleware():
    """创建简化审计中间件"""
    return SimpleAuditMiddleware