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
# 关键：auto_error=False，这样token无效时不会直接抛出401，而是让我们手动处理
security = HTTPBearer(auto_error=False)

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
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Any:
    """获取已认证用户 - 支持中间件认证和HTTPBearer认证"""
    client_ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "unknown")
    user_agent = request.headers.get("User-Agent", "")
    
    # 调试日志
    auth_header = request.headers.get("Authorization", "")
    logger.info(f"认证调试 - Authorization头: {auth_header[:50] if auth_header else '空'}...")
    logger.info(f"认证调试 - credentials对象: {credentials}")
    
    try:
        # 方式1：优先使用中间件已验证的用户信息
        if hasattr(request.state, 'user') and request.state.user:
            from crud import user_crud
            user_id = request.state.user.get('id') if isinstance(request.state.user, dict) else getattr(request.state.user, 'id', None)
            if user_id:
                user = user_crud.get_user(db, user_id=user_id)
                if user:
                    log_audit_event(
                        f"认证成功(中间件) - {request.method} {request.url.path}",
                        {"id": user.id, "username": user.username},
                        {"client_ip": client_ip, "user_agent": user_agent},
                        True
                    )
                    return user
        
        # 方式2：使用HTTPBearer凭据验证
        if credentials and credentials.credentials:
            logger.info(f"认证调试 - 使用HTTPBearer, token前20字符: {credentials.credentials[:20]}...")
            user = get_current_user_from_token(credentials, db)
            log_audit_event(
                f"认证成功(Token) - {request.method} {request.url.path}",
                {"id": user.id, "username": user.username},
                {"client_ip": client_ip, "user_agent": user_agent},
                True
            )
            return user
        
        # 方式3：直接从Authorization头解析（备用方案）
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]  # 去掉 "Bearer " 前缀
            if token and token != "null" and token != "undefined":
                logger.info(f"认证调试 - 使用备用方案解析token")
                from auth import AuthService
                from crud import user_crud
                payload = AuthService.verify_token(token)
                if payload:
                    user_id = int(payload.get("sub"))
                    user = user_crud.get_user(db, user_id=user_id)
                    if user:
                        log_audit_event(
                            f"认证成功(备用) - {request.method} {request.url.path}",
                            {"id": user.id, "username": user.username},
                            {"client_ip": client_ip, "user_agent": user_agent},
                            True
                        )
                        return user
        
        # 没有有效的认证凭据
        logger.warning(f"认证失败 - 无有效凭据, Authorization头: {auth_header[:30] if auth_header else '空'}")
        log_audit_event(
            f"认证失败(无凭据) - {request.method} {request.url.path}",
            {"id": None, "username": "anonymous"},
            {"client_ip": client_ip, "user_agent": user_agent},
            False
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证令牌",
            headers={"WWW-Authenticate": "Bearer"}
        )
        
    except HTTPException as e:
        log_audit_event(
            f"认证失败 - {request.method} {request.url.path} - {e.detail}",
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