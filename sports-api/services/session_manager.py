# 认证会话统一管理服务
# 集成V2认证会话系统，实现单点登录支持，添加会话状态同步
# 需求: 8.5

import uuid
import json
import hashlib
from typing import Dict, Optional, List, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

logger = logging.getLogger(__name__)

class SessionStatus(Enum):
    """会话状态枚举"""
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    SUSPENDED = "suspended"

@dataclass
class SessionInfo:
    """会话信息"""
    session_id: str
    user_id: int
    username: str
    user_role: str
    created_at: datetime
    last_accessed: datetime
    expires_at: datetime
    status: SessionStatus
    client_info: Dict[str, Any]
    permissions: List[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['last_accessed'] = self.last_accessed.isoformat()
        data['expires_at'] = self.expires_at.isoformat()
        data['status'] = self.status.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SessionInfo':
        """从字典创建"""
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['last_accessed'] = datetime.fromisoformat(data['last_accessed'])
        data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        data['status'] = SessionStatus(data['status'])
        return cls(**data)
    
    def is_valid(self) -> bool:
        """检查会话是否有效"""
        if self.status != SessionStatus.ACTIVE:
            return False
        
        if datetime.now() > self.expires_at:
            return False
        
        return True
    
    def is_expired(self) -> bool:
        """检查会话是否过期"""
        return datetime.now() > self.expires_at
    
    def refresh(self, extend_minutes: int = 30) -> None:
        """刷新会话"""
        self.last_accessed = datetime.now()
        self.expires_at = datetime.now() + timedelta(minutes=extend_minutes)

class SessionStorage:
    """会话存储接口"""
    
    def store_session(self, session: SessionInfo) -> bool:
        """存储会话"""
        raise NotImplementedError
    
    def get_session(self, session_id: str) -> Optional[SessionInfo]:
        """获取会话"""
        raise NotImplementedError
    
    def update_session(self, session: SessionInfo) -> bool:
        """更新会话"""
        raise NotImplementedError
    
    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        raise NotImplementedError
    
    def get_user_sessions(self, user_id: int) -> List[SessionInfo]:
        """获取用户的所有会话"""
        raise NotImplementedError
    
    def cleanup_expired_sessions(self) -> int:
        """清理过期会话"""
        raise NotImplementedError

class MemorySessionStorage(SessionStorage):
    """内存会话存储"""
    
    def __init__(self):
        self.sessions: Dict[str, SessionInfo] = {}
        self.user_sessions: Dict[int, List[str]] = {}
    
    def store_session(self, session: SessionInfo) -> bool:
        """存储会话"""
        try:
            self.sessions[session.session_id] = session
            
            # 更新用户会话索引
            if session.user_id not in self.user_sessions:
                self.user_sessions[session.user_id] = []
            
            if session.session_id not in self.user_sessions[session.user_id]:
                self.user_sessions[session.user_id].append(session.session_id)
            
            return True
        except Exception as e:
            logger.error(f"存储会话失败: {e}")
            return False
    
    def get_session(self, session_id: str) -> Optional[SessionInfo]:
        """获取会话"""
        return self.sessions.get(session_id)
    
    def update_session(self, session: SessionInfo) -> bool:
        """更新会话"""
        if session.session_id in self.sessions:
            self.sessions[session.session_id] = session
            return True
        return False
    
    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        try:
            session = self.sessions.pop(session_id, None)
            if session:
                # 从用户会话索引中移除
                user_sessions = self.user_sessions.get(session.user_id, [])
                if session_id in user_sessions:
                    user_sessions.remove(session_id)
                return True
            return False
        except Exception as e:
            logger.error(f"删除会话失败: {e}")
            return False
    
    def get_user_sessions(self, user_id: int) -> List[SessionInfo]:
        """获取用户的所有会话"""
        session_ids = self.user_sessions.get(user_id, [])
        sessions = []
        
        for session_id in session_ids:
            session = self.sessions.get(session_id)
            if session:
                sessions.append(session)
        
        return sessions
    
    def cleanup_expired_sessions(self) -> int:
        """清理过期会话"""
        expired_sessions = []
        current_time = datetime.now()
        
        for session_id, session in self.sessions.items():
            if current_time > session.expires_at:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            self.delete_session(session_id)
        
        return len(expired_sessions)

class RedisSessionStorage(SessionStorage):
    """Redis会话存储"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379/1"):
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not available. Install redis-py: pip install redis")
        
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("Redis会话存储初始化成功")
        except Exception as e:
            logger.error(f"Redis会话存储初始化失败: {e}")
            raise
    
    def _session_key(self, session_id: str) -> str:
        """生成会话键"""
        return f"session:{session_id}"
    
    def _user_sessions_key(self, user_id: int) -> str:
        """生成用户会话键"""
        return f"user_sessions:{user_id}"
    
    def store_session(self, session: SessionInfo) -> bool:
        """存储会话"""
        try:
            session_key = self._session_key(session.session_id)
            user_sessions_key = self._user_sessions_key(session.user_id)
            
            # 存储会话数据
            session_data = json.dumps(session.to_dict())
            ttl = int((session.expires_at - datetime.now()).total_seconds())
            
            if ttl > 0:
                self.redis_client.setex(session_key, ttl, session_data)
                
                # 添加到用户会话集合
                self.redis_client.sadd(user_sessions_key, session.session_id)
                self.redis_client.expire(user_sessions_key, ttl)
                
                return True
            
            return False
        except Exception as e:
            logger.error(f"存储会话失败: {e}")
            return False
    
    def get_session(self, session_id: str) -> Optional[SessionInfo]:
        """获取会话"""
        try:
            session_key = self._session_key(session_id)
            session_data = self.redis_client.get(session_key)
            
            if session_data:
                data = json.loads(session_data)
                return SessionInfo.from_dict(data)
            
            return None
        except Exception as e:
            logger.error(f"获取会话失败: {e}")
            return None
    
    def update_session(self, session: SessionInfo) -> bool:
        """更新会话"""
        return self.store_session(session)
    
    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        try:
            session = self.get_session(session_id)
            if session:
                session_key = self._session_key(session_id)
                user_sessions_key = self._user_sessions_key(session.user_id)
                
                # 删除会话数据
                self.redis_client.delete(session_key)
                
                # 从用户会话集合中移除
                self.redis_client.srem(user_sessions_key, session_id)
                
                return True
            
            return False
        except Exception as e:
            logger.error(f"删除会话失败: {e}")
            return False
    
    def get_user_sessions(self, user_id: int) -> List[SessionInfo]:
        """获取用户的所有会话"""
        try:
            user_sessions_key = self._user_sessions_key(user_id)
            session_ids = self.redis_client.smembers(user_sessions_key)
            
            sessions = []
            for session_id in session_ids:
                session = self.get_session(session_id)
                if session:
                    sessions.append(session)
            
            return sessions
        except Exception as e:
            logger.error(f"获取用户会话失败: {e}")
            return []
    
    def cleanup_expired_sessions(self) -> int:
        """清理过期会话"""
        # Redis会自动清理过期键，这里返回0
        return 0

class SessionManager:
    """会话管理器"""
    
    def __init__(self, storage: Optional[SessionStorage] = None, 
                 default_session_duration: int = 30,
                 max_sessions_per_user: int = 5):
        self.storage = storage or self._create_default_storage()
        self.default_session_duration = default_session_duration  # 分钟
        self.max_sessions_per_user = max_sessions_per_user
        
        logger.info(f"会话管理器初始化: 存储={type(self.storage).__name__}, "
                   f"默认时长={default_session_duration}分钟, "
                   f"最大会话数={max_sessions_per_user}")
    
    def _create_default_storage(self) -> SessionStorage:
        """创建默认存储"""
        try:
            return RedisSessionStorage()
        except Exception:
            logger.warning("Redis不可用，使用内存存储")
            return MemorySessionStorage()
    
    def create_session(self, user_id: int, username: str, user_role: str,
                      client_info: Dict[str, Any] = None,
                      permissions: List[str] = None,
                      session_duration: Optional[int] = None) -> SessionInfo:
        """创建新会话"""
        # 清理用户的旧会话
        self._cleanup_user_sessions(user_id)
        
        # 生成会话ID
        session_id = self._generate_session_id(user_id, username)
        
        # 创建会话信息
        now = datetime.now()
        duration = session_duration or self.default_session_duration
        
        session = SessionInfo(
            session_id=session_id,
            user_id=user_id,
            username=username,
            user_role=user_role,
            created_at=now,
            last_accessed=now,
            expires_at=now + timedelta(minutes=duration),
            status=SessionStatus.ACTIVE,
            client_info=client_info or {},
            permissions=permissions or [],
            metadata={}
        )
        
        # 存储会话
        if self.storage.store_session(session):
            logger.info(f"创建会话成功: 用户={username}, 会话ID={session_id}")
            return session
        else:
            raise Exception("会话存储失败")
    
    def get_session(self, session_id: str) -> Optional[SessionInfo]:
        """获取会话"""
        session = self.storage.get_session(session_id)
        
        if session and session.is_valid():
            # 更新最后访问时间
            session.last_accessed = datetime.now()
            self.storage.update_session(session)
            return session
        elif session and session.is_expired():
            # 删除过期会话
            self.revoke_session(session_id)
        
        return None
    
    def refresh_session(self, session_id: str, extend_minutes: Optional[int] = None) -> bool:
        """刷新会话"""
        session = self.storage.get_session(session_id)
        
        if session and session.is_valid():
            extend_time = extend_minutes or self.default_session_duration
            session.refresh(extend_time)
            
            if self.storage.update_session(session):
                logger.info(f"刷新会话成功: {session_id}")
                return True
        
        return False
    
    def revoke_session(self, session_id: str) -> bool:
        """撤销会话"""
        session = self.storage.get_session(session_id)
        
        if session:
            session.status = SessionStatus.REVOKED
            self.storage.update_session(session)
            
            # 延迟删除（给客户端时间处理）
            logger.info(f"撤销会话: {session_id}")
            return True
        
        return False
    
    def revoke_user_sessions(self, user_id: int, except_session_id: Optional[str] = None) -> int:
        """撤销用户的所有会话"""
        sessions = self.storage.get_user_sessions(user_id)
        revoked_count = 0
        
        for session in sessions:
            if except_session_id and session.session_id == except_session_id:
                continue
            
            if self.revoke_session(session.session_id):
                revoked_count += 1
        
        logger.info(f"撤销用户会话: 用户ID={user_id}, 撤销数量={revoked_count}")
        return revoked_count
    
    def get_user_sessions(self, user_id: int) -> List[SessionInfo]:
        """获取用户的活跃会话"""
        sessions = self.storage.get_user_sessions(user_id)
        active_sessions = []
        
        for session in sessions:
            if session.is_valid():
                active_sessions.append(session)
            elif session.is_expired():
                # 清理过期会话
                self.storage.delete_session(session.session_id)
        
        return active_sessions
    
    def validate_session(self, session_id: str) -> bool:
        """验证会话有效性"""
        session = self.get_session(session_id)
        return session is not None and session.is_valid()
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """获取会话信息"""
        session = self.get_session(session_id)
        
        if session:
            return {
                "session_id": session.session_id,
                "user_id": session.user_id,
                "username": session.username,
                "user_role": session.user_role,
                "created_at": session.created_at.isoformat(),
                "last_accessed": session.last_accessed.isoformat(),
                "expires_at": session.expires_at.isoformat(),
                "status": session.status.value,
                "is_valid": session.is_valid(),
                "permissions": session.permissions,
                "client_info": session.client_info
            }
        
        return None
    
    def cleanup_expired_sessions(self) -> int:
        """清理过期会话"""
        return self.storage.cleanup_expired_sessions()
    
    def get_session_statistics(self) -> Dict[str, Any]:
        """获取会话统计信息"""
        # 这里可以实现更详细的统计逻辑
        return {
            "total_active_sessions": 0,  # 需要实现
            "expired_sessions_cleaned": self.cleanup_expired_sessions(),
            "timestamp": datetime.now().isoformat()
        }
    
    def _generate_session_id(self, user_id: int, username: str) -> str:
        """生成会话ID"""
        unique_data = f"{user_id}:{username}:{datetime.now().isoformat()}:{uuid.uuid4()}"
        return hashlib.sha256(unique_data.encode()).hexdigest()
    
    def _cleanup_user_sessions(self, user_id: int) -> None:
        """清理用户的旧会话"""
        sessions = self.storage.get_user_sessions(user_id)
        
        if len(sessions) >= self.max_sessions_per_user:
            # 按最后访问时间排序，删除最旧的会话
            sessions.sort(key=lambda s: s.last_accessed)
            sessions_to_remove = sessions[:-self.max_sessions_per_user + 1]
            
            for session in sessions_to_remove:
                self.storage.delete_session(session.session_id)
                logger.info(f"清理旧会话: {session.session_id}")

# 单例会话管理器
_session_manager: Optional[SessionManager] = None

def get_session_manager() -> SessionManager:
    """获取会话管理器单例"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager

def create_user_session(user_id: int, username: str, user_role: str,
                       client_info: Dict[str, Any] = None,
                       permissions: List[str] = None) -> SessionInfo:
    """创建用户会话的便捷函数"""
    manager = get_session_manager()
    return manager.create_session(user_id, username, user_role, client_info, permissions)

def validate_user_session(session_id: str) -> bool:
    """验证用户会话的便捷函数"""
    manager = get_session_manager()
    return manager.validate_session(session_id)

def get_user_session_info(session_id: str) -> Optional[Dict[str, Any]]:
    """获取用户会话信息的便捷函数"""
    manager = get_session_manager()
    return manager.get_session_info(session_id)

def revoke_user_session(session_id: str) -> bool:
    """撤销用户会话的便捷函数"""
    manager = get_session_manager()
    return manager.revoke_session(session_id)

if __name__ == "__main__":
    # 测试会话管理器
    print("🧪 测试会话管理器...")
    
    # 创建会话管理器
    manager = SessionManager()
    
    # 创建测试会话
    session = manager.create_session(
        user_id=1,
        username="test_user",
        user_role="admin",
        client_info={"ip": "127.0.0.1", "user_agent": "test"},
        permissions=["read", "write"]
    )
    
    print(f"✅ 创建会话成功: {session.session_id}")
    
    # 验证会话
    is_valid = manager.validate_session(session.session_id)
    print(f"✅ 会话验证: {'有效' if is_valid else '无效'}")
    
    # 获取会话信息
    session_info = manager.get_session_info(session.session_id)
    if session_info:
        print(f"✅ 会话信息: 用户={session_info['username']}, 角色={session_info['user_role']}")
    
    # 刷新会话
    refreshed = manager.refresh_session(session.session_id)
    print(f"✅ 刷新会话: {'成功' if refreshed else '失败'}")
    
    # 获取用户会话
    user_sessions = manager.get_user_sessions(1)
    print(f"✅ 用户会话数量: {len(user_sessions)}")
    
    # 撤销会话
    revoked = manager.revoke_session(session.session_id)
    print(f"✅ 撤销会话: {'成功' if revoked else '失败'}")
    
    print("🎉 会话管理器测试完成！")