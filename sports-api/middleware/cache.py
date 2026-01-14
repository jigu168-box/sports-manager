"""
缓存中间件
提供Redis缓存支持和内存缓存机制
"""
import json
import hashlib
from typing import Any, Optional, Dict, Callable
from functools import wraps
import time
import logging
from datetime import datetime, timedelta

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

logger = logging.getLogger(__name__)


class CacheConfig:
    """缓存配置"""
    REDIS_URL = "redis://localhost:6379/0"
    DEFAULT_TTL = 300  # 5分钟
    MAX_MEMORY_CACHE_SIZE = 1000
    ENABLE_REDIS = REDIS_AVAILABLE
    ENABLE_MEMORY_CACHE = True


class MemoryCache:
    """内存缓存实现"""
    
    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.access_times: Dict[str, float] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if key not in self.cache:
            return None
        
        cache_item = self.cache[key]
        
        # 检查是否过期
        if cache_item['expires_at'] and datetime.now() > cache_item['expires_at']:
            self.delete(key)
            return None
        
        # 更新访问时间
        self.access_times[key] = time.time()
        return cache_item['value']
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        # 如果缓存已满，删除最久未访问的项
        if len(self.cache) >= self.max_size and key not in self.cache:
            self._evict_lru()
        
        expires_at = None
        if ttl:
            expires_at = datetime.now() + timedelta(seconds=ttl)
        
        self.cache[key] = {
            'value': value,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }
        self.access_times[key] = time.time()
    
    def delete(self, key: str) -> None:
        """删除缓存项"""
        self.cache.pop(key, None)
        self.access_times.pop(key, None)
    
    def clear(self) -> None:
        """清空缓存"""
        self.cache.clear()
        self.access_times.clear()
    
    def _evict_lru(self) -> None:
        """删除最久未访问的缓存项"""
        if not self.access_times:
            return
        
        lru_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        self.delete(lru_key)


class RedisCache:
    """Redis缓存实现"""
    
    def __init__(self, redis_url: str = CacheConfig.REDIS_URL):
        if not REDIS_AVAILABLE:
            raise ImportError("Redis not available. Install redis-py: pip install redis")
        
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            # 测试连接
            self.redis_client.ping()
            logger.info("Redis cache initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Redis cache: {e}")
            raise
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        try:
            value = self.redis_client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        try:
            serialized_value = json.dumps(value, default=str)
            if ttl:
                self.redis_client.setex(key, ttl, serialized_value)
            else:
                self.redis_client.set(key, serialized_value)
        except Exception as e:
            logger.error(f"Redis set error: {e}")
    
    def delete(self, key: str) -> None:
        """删除缓存项"""
        try:
            self.redis_client.delete(key)
        except Exception as e:
            logger.error(f"Redis delete error: {e}")
    
    def clear(self, pattern: str = "*") -> None:
        """清空匹配模式的缓存"""
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
        except Exception as e:
            logger.error(f"Redis clear error: {e}")


class CacheManager:
    """缓存管理器"""
    
    def __init__(self):
        self.memory_cache = MemoryCache(CacheConfig.MAX_MEMORY_CACHE_SIZE)
        self.redis_cache = None
        
        # 尝试初始化Redis缓存
        if CacheConfig.ENABLE_REDIS:
            try:
                self.redis_cache = RedisCache()
            except Exception as e:
                logger.warning(f"Redis cache not available, using memory cache only: {e}")
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值（优先Redis，后备内存缓存）"""
        # 先尝试Redis
        if self.redis_cache:
            value = self.redis_cache.get(key)
            if value is not None:
                return value
        
        # 后备内存缓存
        if CacheConfig.ENABLE_MEMORY_CACHE:
            return self.memory_cache.get(key)
        
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        ttl = ttl or CacheConfig.DEFAULT_TTL
        
        # 设置Redis缓存
        if self.redis_cache:
            self.redis_cache.set(key, value, ttl)
        
        # 设置内存缓存
        if CacheConfig.ENABLE_MEMORY_CACHE:
            self.memory_cache.set(key, value, ttl)
    
    def delete(self, key: str) -> None:
        """删除缓存项"""
        if self.redis_cache:
            self.redis_cache.delete(key)
        
        if CacheConfig.ENABLE_MEMORY_CACHE:
            self.memory_cache.delete(key)
    
    def clear(self, pattern: str = "*") -> None:
        """清空缓存"""
        if self.redis_cache:
            self.redis_cache.clear(pattern)
        
        if CacheConfig.ENABLE_MEMORY_CACHE:
            self.memory_cache.clear()


# 全局缓存管理器实例
cache_manager = CacheManager()


def generate_cache_key(*args, **kwargs) -> str:
    """生成缓存键"""
    key_data = {
        'args': args,
        'kwargs': kwargs
    }
    key_str = json.dumps(key_data, sort_keys=True, default=str)
    return hashlib.md5(key_str.encode()).hexdigest()


def cached(ttl: Optional[int] = None, key_prefix: str = ""):
    """缓存装饰器"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{key_prefix}:{func.__name__}:{generate_cache_key(*args, **kwargs)}"
            
            # 尝试从缓存获取
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit for key: {cache_key}")
                return cached_result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl)
            logger.debug(f"Cache set for key: {cache_key}")
            
            return result
        
        # 添加缓存清理方法
        wrapper.clear_cache = lambda pattern="*": cache_manager.clear(f"{key_prefix}:{func.__name__}:{pattern}")
        
        return wrapper
    return decorator


def cache_invalidate(pattern: str) -> None:
    """缓存失效"""
    cache_manager.clear(pattern)


# 预定义的缓存键前缀
class CacheKeys:
    PHYSICAL_TEST = "physical_test"
    SPORTS_MEET = "sports_meet"
    STATISTICS = "statistics"
    STUDENT_DATA = "student_data"
    CLASS_DATA = "class_data"