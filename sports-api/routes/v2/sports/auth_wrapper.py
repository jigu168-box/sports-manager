#!/usr/bin/env python3
"""
体育系统认证包装器
直接在路由级别实现认证和权限控制
"""

from functools import wraps
from typing import Optional, Any
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import logging
import json
import os
from datetime import datetime

from database import get_db
from auth import get_current_user_from_token, PermissionType, has_permission

logger = logging.getLogger(__name__)
security = HTTPBearer()

# 确保logs目录存在
os.makedirs("logs", exist_ok=True)

def log_audit_event(operation: str, user_info: dict, request_info: dict, success: bool):
    """记录审计事件"""
    try:
        audit_record = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "user_id": user_info.get("id"),
            "username": user_info.get("username"),
            "client_ip": request_info.get("client_ip", "unknown"),
            "user_agent": request_info.get("user_agent", ""),
            "success": success
        }
        
        # 写入审计日志文件
        with open("logs/audit.log", "a", encoding="utf-8") as f:
            f.write(json.dumps(audit_record, ensure_ascii=False) + "\n")
            
    except Exception as e:
        logger.error(f"审计日志记录失败: {e}")

def get_authenticated_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Any:
    """获取已认证用户"""
    try:
        user = get_current_user_from_token(credentials, db)
        
        # 记录成功认证
        client_ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown")
        user_agent = request.headers.get("User-Agent", "")
        
        log_audit_event(
            f"认证成功 - {request.method} {request.url.path}",
            {"id": user.id, "username": user.username},
            {"client_ip": client_ip, "user_agent": user_agent},
            True
        )
        
        return user
        
    except HTTPException as e:
        # 记录认证失败
        client_ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown")
        user_agent = request.headers.get("User-Agent", "")
        
        log_audit_event(
            f"认证失败 - {request.method} {request.url.path}",
            {"id": None, "username": "anonymous"},
            {"client_ip": client_ip, "user_agent": user_agent},
            False
        )
        
        raise e

def require_permission_wrapper(permission: PermissionType):
    """权限检查包装器"""
    def dependency(
        request: Request,
        user = Depends(get_authenticated_user)
    ):
        if not has_permission(user, permission):
            # 记录权限拒绝
            client_ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown")
            user_agent = request.headers.get("User-Agent", "")
            
            log_audit_event(
                f"权限拒绝 - {request.method} {request.url.path} - 需要权限: {permission.value}",
                {"id": user.id, "username": user.username},
                {"client_ip": client_ip, "user_agent": user_agent},
                False
            )
            
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足，需要权限: {permission.value}"
            )
        
        return user
    
    return Depends(dependency)

def require_authenticated():
    """要求认证的依赖"""
    return Depends(get_authenticated_user)

def require_physical_test_read():
    """要求体测读取权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_READ)

def require_physical_test_create():
    """要求体测创建权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_CREATE)

def require_physical_test_update():
    """要求体测更新权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_UPDATE)

def require_physical_test_delete():
    """要求体测删除权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_DELETE)

def require_physical_test_approve():
    """要求体测审核权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_APPROVE)

def require_physical_test_export():
    """要求体测导出权限"""
    return require_permission_wrapper(PermissionType.PHYSICAL_TEST_EXPORT)