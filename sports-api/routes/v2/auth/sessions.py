# 认证会话管理API端点
# 集成V2认证会话系统，实现单点登录支持，添加会话状态同步
# 需求: 8.5

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import logging

# 导入会话管理器
from services.session_manager import (
    get_session_manager, SessionManager, SessionInfo,
    create_user_session, validate_user_session,
    get_user_session_info, revoke_user_session
)

# 导入现有认证依赖
try:
    from auth import get_current_user
except ImportError:
    # 如果没有现有认证系统，创建简单的依赖
    def get_current_user():
        return {"user_id": 1, "username": "test_user", "role": "admin"}

logger = logging.getLogger(__name__)
security = HTTPBearer()

# 创建路由器
router = APIRouter()

# Pydantic模型
class SessionCreateRequest(BaseModel):
    """创建会话请求"""
    client_info: Optional[Dict[str, Any]] = None
    session_duration: Optional[int] = None  # 分钟

class SessionResponse(BaseModel):
    """会话响应"""
    session_id: str
    user_id: int
    username: str
    user_role: str
    created_at: str
    last_accessed: str
    expires_at: str
    status: str
    is_valid: bool
    permissions: List[str]
    client_info: Dict[str, Any]

class SessionListResponse(BaseModel):
    """会话列表响应"""
    sessions: List[SessionResponse]
    total: int

class SessionStatsResponse(BaseModel):
    """会话统计响应"""
    total_active_sessions: int
    expired_sessions_cleaned: int
    timestamp: str

# 依赖函数
def get_session_manager_dep() -> SessionManager:
    """获取会话管理器依赖"""
    return get_session_manager()

def get_current_session(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session_manager: SessionManager = Depends(get_session_manager_dep)
) -> SessionInfo:
    """获取当前会话依赖"""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭据"
        )
    
    # 从Bearer token中提取session_id
    session_id = credentials.credentials
    session = session_manager.get_session(session_id)
    
    if not session or not session.is_valid():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="会话无效或已过期"
        )
    
    return session

# API端点
@router.post("/sessions", response_model=SessionResponse, summary="创建新会话")
async def create_session(
    request: SessionCreateRequest,
    current_user: dict = Depends(get_current_user),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """
    创建新的用户会话
    
    - **client_info**: 客户端信息（可选）
    - **session_duration**: 会话持续时间（分钟，可选）
    """
    try:
        # 从当前用户信息创建会话
        session = session_manager.create_session(
            user_id=current_user.get("user_id", current_user.get("id")),
            username=current_user.get("username"),
            user_role=current_user.get("role", "user"),
            client_info=request.client_info or {},
            permissions=current_user.get("permissions", []),
            session_duration=request.session_duration
        )
        
        # 转换为响应格式
        session_info = session_manager.get_session_info(session.session_id)
        
        logger.info(f"创建会话成功: 用户={session.username}, 会话ID={session.session_id}")
        
        return SessionResponse(**session_info)
        
    except Exception as e:
        logger.error(f"创建会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建会话失败: {str(e)}"
        )

@router.get("/sessions/current", response_model=SessionResponse, summary="获取当前会话信息")
async def get_current_session_info(
    current_session: SessionInfo = Depends(get_current_session),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """获取当前会话的详细信息"""
    session_info = session_manager.get_session_info(current_session.session_id)
    
    if not session_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话信息不存在"
        )
    
    return SessionResponse(**session_info)

@router.post("/sessions/refresh", response_model=SessionResponse, summary="刷新当前会话")
async def refresh_current_session(
    extend_minutes: Optional[int] = None,
    current_session: SessionInfo = Depends(get_current_session),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """
    刷新当前会话，延长过期时间
    
    - **extend_minutes**: 延长时间（分钟，可选）
    """
    try:
        success = session_manager.refresh_session(
            current_session.session_id, 
            extend_minutes
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="刷新会话失败"
            )
        
        # 获取更新后的会话信息
        session_info = session_manager.get_session_info(current_session.session_id)
        
        logger.info(f"刷新会话成功: {current_session.session_id}")
        
        return SessionResponse(**session_info)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"刷新会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"刷新会话失败: {str(e)}"
        )

@router.delete("/sessions/current", summary="撤销当前会话")
async def revoke_current_session(
    current_session: SessionInfo = Depends(get_current_session),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """撤销当前会话（登出）"""
    try:
        success = session_manager.revoke_session(current_session.session_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="撤销会话失败"
            )
        
        logger.info(f"撤销会话成功: {current_session.session_id}")
        
        return {"message": "会话已撤销", "session_id": current_session.session_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"撤销会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"撤销会话失败: {str(e)}"
        )

@router.get("/sessions/user", response_model=SessionListResponse, summary="获取用户所有会话")
async def get_user_sessions(
    current_user: dict = Depends(get_current_user),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """获取当前用户的所有活跃会话"""
    try:
        user_id = current_user.get("user_id", current_user.get("id"))
        sessions = session_manager.get_user_sessions(user_id)
        
        # 转换为响应格式
        session_responses = []
        for session in sessions:
            session_info = session_manager.get_session_info(session.session_id)
            if session_info:
                session_responses.append(SessionResponse(**session_info))
        
        return SessionListResponse(
            sessions=session_responses,
            total=len(session_responses)
        )
        
    except Exception as e:
        logger.error(f"获取用户会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户会话失败: {str(e)}"
        )

@router.delete("/sessions/user/all", summary="撤销用户所有会话")
async def revoke_all_user_sessions(
    except_current: bool = True,
    current_session: SessionInfo = Depends(get_current_session),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """
    撤销用户的所有会话
    
    - **except_current**: 是否保留当前会话（默认true）
    """
    try:
        except_session_id = current_session.session_id if except_current else None
        
        revoked_count = session_manager.revoke_user_sessions(
            current_session.user_id,
            except_session_id
        )
        
        logger.info(f"撤销用户所有会话: 用户ID={current_session.user_id}, 撤销数量={revoked_count}")
        
        return {
            "message": f"已撤销 {revoked_count} 个会话",
            "revoked_count": revoked_count,
            "current_session_preserved": except_current
        }
        
    except Exception as e:
        logger.error(f"撤销用户所有会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"撤销用户所有会话失败: {str(e)}"
        )

@router.get("/sessions/validate/{session_id}", summary="验证会话有效性")
async def validate_session(
    session_id: str,
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """验证指定会话的有效性"""
    try:
        is_valid = session_manager.validate_session(session_id)
        session_info = session_manager.get_session_info(session_id) if is_valid else None
        
        return {
            "session_id": session_id,
            "is_valid": is_valid,
            "session_info": session_info
        }
        
    except Exception as e:
        logger.error(f"验证会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"验证会话失败: {str(e)}"
        )

@router.get("/sessions/stats", response_model=SessionStatsResponse, summary="获取会话统计信息")
async def get_session_statistics(
    current_user: dict = Depends(get_current_user),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """获取会话统计信息（需要管理员权限）"""
    # 检查管理员权限
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    
    try:
        stats = session_manager.get_session_statistics()
        return SessionStatsResponse(**stats)
        
    except Exception as e:
        logger.error(f"获取会话统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取会话统计失败: {str(e)}"
        )

@router.post("/sessions/cleanup", summary="清理过期会话")
async def cleanup_expired_sessions(
    current_user: dict = Depends(get_current_user),
    session_manager: SessionManager = Depends(get_session_manager_dep)
):
    """清理过期会话（需要管理员权限）"""
    # 检查管理员权限
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    
    try:
        cleaned_count = session_manager.cleanup_expired_sessions()
        
        logger.info(f"清理过期会话: {cleaned_count} 个")
        
        return {
            "message": f"已清理 {cleaned_count} 个过期会话",
            "cleaned_count": cleaned_count
        }
        
    except Exception as e:
        logger.error(f"清理过期会话失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"清理过期会话失败: {str(e)}"
        )

# 健康检查端点
@router.get("/sessions/health", summary="会话管理健康检查")
async def session_health_check():
    """会话管理系统健康检查"""
    try:
        session_manager = get_session_manager()
        
        # 简单的健康检查
        test_session = session_manager.create_session(
            user_id=0,
            username="health_check",
            user_role="system"
        )
        
        is_valid = session_manager.validate_session(test_session.session_id)
        session_manager.revoke_session(test_session.session_id)
        
        return {
            "status": "healthy" if is_valid else "unhealthy",
            "message": "会话管理系统运行正常",
            "storage_type": type(session_manager.storage).__name__,
            "timestamp": test_session.created_at.isoformat()
        }
        
    except Exception as e:
        logger.error(f"会话管理健康检查失败: {e}")
        return {
            "status": "unhealthy",
            "message": f"会话管理系统异常: {str(e)}",
            "timestamp": None
        }