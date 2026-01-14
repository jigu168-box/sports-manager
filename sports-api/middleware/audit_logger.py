#!/usr/bin/env python3
"""
审计日志中间件
记录所有关键操作的审计日志
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
import logging

# 配置审计日志
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)

# 创建文件处理器
audit_handler = logging.FileHandler("logs/audit.log", encoding='utf-8')
audit_formatter = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
audit_handler.setFormatter(audit_formatter)
audit_logger.addHandler(audit_handler)

class AuditLogMiddleware(BaseHTTPMiddleware):
    """审计日志中间件"""
    
    def __init__(self, app):
        super().__init__(app)
        
        # 需要审计的操作类型
        self.audit_operations = {
            # 认证操作
            "POST /api/v2/auth/login": "用户登录",
            "POST /api/v2/auth/logout": "用户登出",
            "POST /api/v2/auth/register": "用户注册",
            "POST /api/v2/auth/change-password": "修改密码",
            
            # 用户管理操作
            "POST /api/v2/admin/users/": "创建用户",
            "PUT /api/v2/admin/users/": "更新用户",
            "DELETE /api/v2/admin/users/": "删除用户",
            "PUT /api/v2/admin/users/*/role": "修改用户角色",
            "PUT /api/v2/admin/users/*/status": "修改用户状态",
            "POST /api/v2/admin/users/*/reset-password": "重置用户密码",
            
            # 体测管理操作
            "POST /api/v2/sports/tests/": "创建体测记录",
            "PUT /api/v2/sports/tests/": "更新体测记录",
            "DELETE /api/v2/sports/tests/": "删除体测记录",
            "POST /api/v2/sports/tests/batch-import": "批量导入体测记录",
            "PUT /api/v2/sports/tests/approve": "审核体测记录",
            "POST /api/v2/sports/tests/records/batch-update": "批量更新体测记录",
            "DELETE /api/v2/sports/tests/records/batch": "批量删除体测记录",
            "GET /api/v2/sports/tests/export": "导出体测数据",
            
            # 学生管理操作
            "POST /api/v2/academic/students/": "创建学生",
            "PUT /api/v2/academic/students/": "更新学生",
            "DELETE /api/v2/academic/students/": "删除学生",
            "POST /api/v2/academic/students/batch-import": "批量导入学生",
            
            # 班级管理操作
            "POST /api/v2/academic/classes/": "创建班级",
            "PUT /api/v2/academic/classes/": "更新班级",
            "DELETE /api/v2/academic/classes/": "删除班级",
            
            # 系统管理操作
            "POST /api/v2/admin/system/backup": "创建系统备份",
            "POST /api/v2/admin/system/maintenance": "切换维护模式",
            "PUT /api/v2/admin/system/settings": "更新系统设置",
            "POST /api/v2/admin/system/clear-cache": "清理系统缓存",
        }
    
    def get_client_ip(self, request: Request) -> str:
        """获取客户端IP"""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def get_user_info(self, request: Request) -> Dict[str, Any]:
        """从请求中获取用户信息"""
        user_info = {
            "user_id": None,
            "username": None,
            "role": None
        }
        
        # 尝试从请求状态中获取用户信息
        if hasattr(request.state, "user"):
            user = request.state.user
            user_info.update({
                "user_id": getattr(user, "id", None),
                "username": getattr(user, "username", None),
                "role": getattr(user, "role", None)
            })
        
        return user_info
    
    def should_audit(self, request: Request) -> bool:
        """判断是否需要审计"""
        method = request.method
        path = request.url.path
        
        # 检查精确匹配
        operation_key = f"{method} {path}"
        if operation_key in self.audit_operations:
            return True
        
        # 检查模式匹配（用于带参数的路径）
        for pattern in self.audit_operations.keys():
            if "*" in pattern:
                # 简单的通配符匹配
                pattern_parts = pattern.split("*")
                if len(pattern_parts) == 2:
                    prefix, suffix = pattern_parts
                    if operation_key.startswith(prefix) and operation_key.endswith(suffix):
                        return True
        
        return False
    
    def get_operation_description(self, request: Request) -> str:
        """获取操作描述"""
        method = request.method
        path = request.url.path
        
        # 检查精确匹配
        operation_key = f"{method} {path}"
        if operation_key in self.audit_operations:
            return self.audit_operations[operation_key]
        
        # 检查模式匹配
        for pattern, description in self.audit_operations.items():
            if "*" in pattern:
                pattern_parts = pattern.split("*")
                if len(pattern_parts) == 2:
                    prefix, suffix = pattern_parts
                    if operation_key.startswith(prefix) and operation_key.endswith(suffix):
                        return description
        
        return f"{method} {path}"
    
    async def log_audit_event(
        self,
        request: Request,
        response: Response,
        start_time: float,
        request_body: Optional[str] = None
    ):
        """记录审计事件"""
        try:
            end_time = time.time()
            duration = round((end_time - start_time) * 1000, 2)  # 毫秒
            
            # 获取基本信息
            client_ip = self.get_client_ip(request)
            user_info = self.get_user_info(request)
            operation = self.get_operation_description(request)
            
            # 构建审计日志记录
            audit_record = {
                "timestamp": datetime.now().isoformat(),
                "operation": operation,
                "method": request.method,
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "client_ip": client_ip,
                "user_agent": request.headers.get("user-agent", ""),
                "user_id": user_info["user_id"],
                "username": user_info["username"],
                "user_role": user_info["role"],
                "status_code": response.status_code,
                "duration_ms": duration,
                "success": 200 <= response.status_code < 400,
            }
            
            # 添加请求体信息（敏感信息需要脱敏）
            if request_body and request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body_data = json.loads(request_body)
                    # 脱敏处理
                    sanitized_body = self.sanitize_request_body(body_data)
                    audit_record["request_body"] = sanitized_body
                except (json.JSONDecodeError, UnicodeDecodeError):
                    audit_record["request_body"] = "[非JSON数据]"
            
            # 记录审计日志
            audit_logger.info(json.dumps(audit_record, ensure_ascii=False))
            
        except Exception as e:
            # 审计日志记录失败不应该影响正常请求
            audit_logger.error(f"审计日志记录失败: {str(e)}")
    
    def sanitize_request_body(self, data: Any) -> Any:
        """脱敏处理请求体数据"""
        if isinstance(data, dict):
            sanitized = {}
            for key, value in data.items():
                key_lower = key.lower()
                
                # 敏感字段脱敏
                if any(sensitive in key_lower for sensitive in [
                    "password", "passwd", "pwd", "secret", "token", "key",
                    "credit", "card", "ssn", "id_card", "phone", "mobile"
                ]):
                    sanitized[key] = "[已脱敏]"
                elif isinstance(value, (dict, list)):
                    sanitized[key] = self.sanitize_request_body(value)
                else:
                    sanitized[key] = value
            return sanitized
        elif isinstance(data, list):
            return [self.sanitize_request_body(item) for item in data]
        else:
            return data
    
    async def dispatch(self, request: Request, call_next):
        """中间件主处理函数"""
        start_time = time.time()
        request_body = None
        
        # 检查是否需要审计
        if not self.should_audit(request):
            return await call_next(request)
        
        # 读取请求体（如果需要）
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                if body:
                    request_body = body.decode('utf-8', errors='ignore')
                    
                    # 重新设置请求体
                    async def receive():
                        return {"type": "http.request", "body": body}
                    
                    request._receive = receive
            except Exception:
                pass
        
        # 处理请求
        response = await call_next(request)
        
        # 记录审计日志
        await self.log_audit_event(request, response, start_time, request_body)
        
        return response

def create_audit_middleware():
    """创建审计日志中间件"""
    return AuditLogMiddleware