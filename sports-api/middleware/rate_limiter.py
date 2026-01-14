#!/usr/bin/env python3
"""
API限流中间件
提供基于IP和用户的请求频率限制
"""

import time
import asyncio
from typing import Dict, Optional, Tuple
from collections import defaultdict, deque
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import redis
import json
from datetime import datetime, timedelta

class InMemoryRateLimiter:
    """内存版本的限流器（用于开发环境）"""
    
    def __init__(self):
        self.requests = defaultdict(deque)  # IP -> deque of timestamps
        self.user_requests = defaultdict(deque)  # user_id -> deque of timestamps
        self.blocked_ips = {}  # IP -> block_until_timestamp
        self.failed_attempts = defaultdict(int)  # IP -> failed_count
    
    def is_rate_limited(self, key: str, limit: int, window: int) -> Tuple[bool, int]:
        """检查是否超过限流"""
        now = time.time()
        requests = self.requests[key]
        
        # 清理过期的请求记录
        while requests and requests[0] <= now - window:
            requests.popleft()
        
        # 检查是否超过限制
        if len(requests) >= limit:
            # 计算重置时间
            reset_time = int(requests[0] + window)
            return True, reset_time
        
        # 记录当前请求
        requests.append(now)
        return False, 0
    
    def is_ip_blocked(self, ip: str) -> bool:
        """检查IP是否被阻止"""
        if ip in self.blocked_ips:
            if time.time() < self.blocked_ips[ip]:
                return True
            else:
                # 解除阻止
                del self.blocked_ips[ip]
                if ip in self.failed_attempts:
                    del self.failed_attempts[ip]
        return False
    
    def record_failed_attempt(self, ip: str):
        """记录失败尝试"""
        self.failed_attempts[ip] += 1
        
        # 如果失败次数过多，阻止IP
        if self.failed_attempts[ip] >= 10:  # 10次失败后阻止1小时
            self.blocked_ips[ip] = time.time() + 3600
    
    def clear_failed_attempts(self, ip: str):
        """清除失败尝试记录"""
        if ip in self.failed_attempts:
            del self.failed_attempts[ip]

class RedisRateLimiter:
    """Redis版本的限流器（用于生产环境）"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        try:
            self.redis = redis.from_url(redis_url, decode_responses=True)
            self.redis.ping()  # 测试连接
            self.available = True
        except Exception:
            self.available = False
            self.fallback = InMemoryRateLimiter()
    
    def is_rate_limited(self, key: str, limit: int, window: int) -> Tuple[bool, int]:
        """检查是否超过限流"""
        if not self.available:
            return self.fallback.is_rate_limited(key, limit, window)
        
        try:
            pipe = self.redis.pipeline()
            now = time.time()
            
            # 使用滑动窗口算法
            pipe.zremrangebyscore(key, 0, now - window)
            pipe.zcard(key)
            pipe.zadd(key, {str(now): now})
            pipe.expire(key, window)
            
            results = pipe.execute()
            current_requests = results[1]
            
            if current_requests >= limit:
                # 获取最早的请求时间来计算重置时间
                earliest = self.redis.zrange(key, 0, 0, withscores=True)
                if earliest:
                    reset_time = int(earliest[0][1] + window)
                    return True, reset_time
            
            return False, 0
            
        except Exception:
            # Redis出错时使用内存限流器
            return self.fallback.is_rate_limited(key, limit, window)
    
    def is_ip_blocked(self, ip: str) -> bool:
        """检查IP是否被阻止"""
        if not self.available:
            return self.fallback.is_ip_blocked(ip)
        
        try:
            blocked_until = self.redis.get(f"blocked:{ip}")
            if blocked_until:
                if time.time() < float(blocked_until):
                    return True
                else:
                    self.redis.delete(f"blocked:{ip}")
                    self.redis.delete(f"failed:{ip}")
            return False
        except Exception:
            return self.fallback.is_ip_blocked(ip)
    
    def record_failed_attempt(self, ip: str):
        """记录失败尝试"""
        if not self.available:
            return self.fallback.record_failed_attempt(ip)
        
        try:
            failed_count = self.redis.incr(f"failed:{ip}")
            self.redis.expire(f"failed:{ip}", 3600)  # 1小时过期
            
            if failed_count >= 10:
                # 阻止IP 1小时
                self.redis.set(f"blocked:{ip}", time.time() + 3600, ex=3600)
        except Exception:
            self.fallback.record_failed_attempt(ip)
    
    def clear_failed_attempts(self, ip: str):
        """清除失败尝试记录"""
        if not self.available:
            return self.fallback.clear_failed_attempts(ip)
        
        try:
            self.redis.delete(f"failed:{ip}")
        except Exception:
            self.fallback.clear_failed_attempts(ip)

class RateLimitMiddleware:
    """限流中间件"""
    
    def __init__(self, redis_url: Optional[str] = None):
        if redis_url:
            self.limiter = RedisRateLimiter(redis_url)
        else:
            self.limiter = InMemoryRateLimiter()
        
        # 限流规则配置
        self.rules = {
            # 全局限流：每分钟100个请求
            "global": {"limit": 100, "window": 60},
            # 登录接口：每分钟5次尝试
            "auth": {"limit": 5, "window": 60},
            # 上传接口：每分钟10次
            "upload": {"limit": 10, "window": 60},
            # 导出接口：每小时20次
            "export": {"limit": 20, "window": 3600},
            # 用户限流：每分钟50个请求
            "user": {"limit": 50, "window": 60},
        }
    
    def get_client_ip(self, request: Request) -> str:
        """获取客户端IP"""
        # 检查代理头部
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def get_rate_limit_key(self, request: Request, rule_type: str) -> str:
        """生成限流键"""
        ip = self.get_client_ip(request)
        path = request.url.path
        
        if rule_type == "user":
            # 如果有用户信息，使用用户ID
            user_id = getattr(request.state, "user_id", None)
            if user_id:
                return f"user:{user_id}"
        
        return f"{rule_type}:{ip}:{path}"
    
    def get_rule_type(self, request: Request) -> str:
        """根据请求路径确定限流规则类型"""
        path = request.url.path
        
        if "/auth/" in path:
            return "auth"
        elif "/upload/" in path:
            return "upload"
        elif "/export/" in path:
            return "export"
        else:
            return "global"
    
    async def __call__(self, request: Request, call_next):
        """中间件处理函数"""
        ip = self.get_client_ip(request)
        
        # 检查IP是否被阻止
        if self.limiter.is_ip_blocked(ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "IP已被暂时阻止",
                    "message": "由于多次失败尝试，您的IP已被暂时阻止访问",
                    "retry_after": 3600
                }
            )
        
        # 确定限流规则
        rule_type = self.get_rule_type(request)
        rule = self.rules[rule_type]
        
        # 检查限流
        key = self.get_rate_limit_key(request, rule_type)
        is_limited, reset_time = self.limiter.is_rate_limited(
            key, rule["limit"], rule["window"]
        )
        
        if is_limited:
            retry_after = reset_time - int(time.time())
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "请求过于频繁",
                    "message": f"您的请求过于频繁，请稍后再试",
                    "retry_after": retry_after,
                    "limit": rule["limit"],
                    "window": rule["window"]
                },
                headers={
                    "X-RateLimit-Limit": str(rule["limit"]),
                    "X-RateLimit-Window": str(rule["window"]),
                    "X-RateLimit-Reset": str(reset_time),
                    "Retry-After": str(retry_after)
                }
            )
        
        # 处理请求
        try:
            response = await call_next(request)
            
            # 如果是认证成功，清除失败记录
            if rule_type == "auth" and response.status_code == 200:
                self.limiter.clear_failed_attempts(ip)
            
            return response
            
        except Exception as e:
            # 如果是认证失败，记录失败尝试
            if rule_type == "auth":
                self.limiter.record_failed_attempt(ip)
            raise e

# 创建全局限流器实例
def create_rate_limiter(redis_url: Optional[str] = None) -> RateLimitMiddleware:
    """创建限流中间件实例"""
    return RateLimitMiddleware(redis_url)