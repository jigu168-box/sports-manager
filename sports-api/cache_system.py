#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单缓存系统
Simple Caching System for V2 Performance Optimization
"""

import time
import json
import hashlib
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import threading

class SimpleCache:
    """简单的内存缓存系统"""
    
    def __init__(self, default_ttl: int = 300):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.lock = threading.RLock()
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0
        }
    
    def _generate_key(self, key: str) -> str:
        """生成缓存键"""
        if isinstance(key, str):
            return hashlib.md5(key.encode()).hexdigest()
        return hashlib.md5(str(key).encode()).hexdigest()
    
    def _is_expired(self, item: Dict[str, Any]) -> bool:
        """检查缓存项是否过期"""
        if item.get("expires_at") is None:
            return False
        return datetime.now() > item["expires_at"]
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            
            if cache_key not in self.cache:
                self.stats["misses"] += 1
                return None
            
            item = self.cache[cache_key]
            
            if self._is_expired(item):
                del self.cache[cache_key]
                self.stats["misses"] += 1
                return None
            
            self.stats["hits"] += 1
            return item["value"]
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            ttl = ttl or self.default_ttl
            
            expires_at = datetime.now() + timedelta(seconds=ttl) if ttl > 0 else None
            
            self.cache[cache_key] = {
                "value": value,
                "created_at": datetime.now(),
                "expires_at": expires_at,
                "ttl": ttl
            }
            
            self.stats["sets"] += 1
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            
            if cache_key in self.cache:
                del self.cache[cache_key]
                self.stats["deletes"] += 1
                return True
            
            return False
    
    def clear(self) -> None:
        """清空缓存"""
        with self.lock:
            self.cache.clear()
            self.stats = {
                "hits": 0,
                "misses": 0,
                "sets": 0,
                "deletes": 0
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        with self.lock:
            total_requests = self.stats["hits"] + self.stats["misses"]
            hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                **self.stats,
                "total_requests": total_requests,
                "hit_rate": round(hit_rate, 2),
                "cache_size": len(self.cache)
            }
    
    def cleanup_expired(self) -> int:
        """清理过期缓存项"""
        with self.lock:
            expired_keys = []
            
            for cache_key, item in self.cache.items():
                if self._is_expired(item):
                    expired_keys.append(cache_key)
            
            for key in expired_keys:
                del self.cache[key]
            
            return len(expired_keys)

# 全局缓存实例
cache = SimpleCache(default_ttl=300)  # 5分钟默认TTL

# 缓存装饰器
def cached(ttl: int = 300, key_prefix: str = ""):
    """缓存装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{key_prefix}:{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
            
            # 尝试从缓存获取
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

# API响应缓存中间件
class CacheMiddleware:
    """API响应缓存中间件"""
    
    def __init__(self, default_ttl: int = 60):
        self.default_ttl = default_ttl
        self.cacheable_methods = {"GET"}
        self.cache_headers = {
            "Cache-Control": f"public, max-age={default_ttl}",
            "X-Cache": "HIT"
        }
    
    def should_cache(self, request) -> bool:
        """判断请求是否应该缓存"""
        return (
            request.method in self.cacheable_methods and
            not any(param in str(request.url) for param in ["admin", "auth", "login"])
        )
    
    def generate_cache_key(self, request) -> str:
        """生成请求缓存键"""
        return f"api_response:{request.method}:{request.url}"
    
    async def __call__(self, request, call_next):
        """中间件处理函数"""
        if not self.should_cache(request):
            return await call_next(request)
        
        cache_key = self.generate_cache_key(request)
        
        # 尝试从缓存获取响应
        cached_response = cache.get(cache_key)
        if cached_response:
            from fastapi.responses import JSONResponse
            response = JSONResponse(content=cached_response["content"])
            response.headers.update(self.cache_headers)
            return response
        
        # 执行请求
        response = await call_next(request)
        
        # 缓存成功响应
        if response.status_code == 200:
            try:
                # 读取响应内容
                body = b""
                async for chunk in response.body_iterator:
                    body += chunk
                
                # 解析JSON内容
                content = json.loads(body.decode())
                
                # 缓存响应
                cache.set(cache_key, {"content": content}, self.default_ttl)
                
                # 重新创建响应
                from fastapi.responses import JSONResponse
                new_response = JSONResponse(content=content)
                new_response.headers.update(response.headers)
                new_response.headers["X-Cache"] = "MISS"
                
                return new_response
                
            except Exception:
                # 如果缓存失败，返回原响应
                pass
        
        return response
