#!/usr/bin/env python3
"""
安全中间件
提供各种安全防护功能
"""

import re
import json
import hashlib
from typing import List, Dict, Any, Optional
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
security_logger = logging.getLogger("security")

class SecurityMiddleware(BaseHTTPMiddleware):
    """安全中间件"""
    
    def __init__(self, app, config: Dict[str, Any] = None):
        super().__init__(app)
        self.config = config or {}
        
        # SQL注入检测模式
        self.sql_injection_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
            r"(\b(OR|AND)\s+\d+\s*=\s*\d+)",
            r"(\b(OR|AND)\s+['\"]?\w+['\"]?\s*=\s*['\"]?\w+['\"]?)",
            r"(--|#|/\*|\*/)",
            r"(\bUNION\s+SELECT\b)",
            r"(\bINTO\s+OUTFILE\b)",
            r"(\bLOAD_FILE\b)",
        ]
        
        # XSS检测模式
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"on\w+\s*=",
            r"<iframe[^>]*>",
            r"<object[^>]*>",
            r"<embed[^>]*>",
            r"<link[^>]*>",
            r"<meta[^>]*>",
        ]
        
        # 路径遍历检测模式
        self.path_traversal_patterns = [
            r"\.\./",
            r"\.\.\\",
            r"%2e%2e%2f",
            r"%2e%2e\\",
            r"..%2f",
            r"..%5c",
        ]
        
        # 危险文件扩展名
        self.dangerous_extensions = [
            ".exe", ".bat", ".cmd", ".com", ".pif", ".scr", ".vbs", ".js",
            ".jar", ".php", ".asp", ".aspx", ".jsp", ".py", ".rb", ".pl"
        ]
        
        # 可疑用户代理
        self.suspicious_user_agents = [
            "sqlmap", "nikto", "nmap", "masscan", "nessus", "openvas",
            "burpsuite", "owasp", "w3af", "skipfish", "arachni"
        ]
    
    def detect_sql_injection(self, text: str) -> bool:
        """检测SQL注入"""
        if not text:
            return False
        
        text_lower = text.lower()
        for pattern in self.sql_injection_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False
    
    def detect_xss(self, text: str) -> bool:
        """检测XSS攻击"""
        if not text:
            return False
        
        text_lower = text.lower()
        for pattern in self.xss_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False
    
    def detect_path_traversal(self, text: str) -> bool:
        """检测路径遍历攻击"""
        if not text:
            return False
        
        text_lower = text.lower()
        for pattern in self.path_traversal_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        return False
    
    def check_file_upload_security(self, filename: str, content_type: str) -> List[str]:
        """检查文件上传安全性"""
        issues = []
        
        if not filename:
            return issues
        
        filename_lower = filename.lower()
        
        # 检查危险扩展名
        for ext in self.dangerous_extensions:
            if filename_lower.endswith(ext):
                issues.append(f"危险文件扩展名: {ext}")
        
        # 检查双扩展名
        if filename_lower.count('.') > 1:
            parts = filename_lower.split('.')
            if len(parts) > 2 and any(ext in self.dangerous_extensions for ext in [f".{part}" for part in parts[1:]]):
                issues.append("可疑的双扩展名")
        
        # 检查文件名中的路径遍历
        if self.detect_path_traversal(filename):
            issues.append("文件名包含路径遍历字符")
        
        # 检查MIME类型不匹配
        if content_type and filename_lower.endswith(('.jpg', '.jpeg', '.png', '.gif')):
            if not content_type.startswith('image/'):
                issues.append("MIME类型与文件扩展名不匹配")
        
        return issues
    
    def is_suspicious_user_agent(self, user_agent: str) -> bool:
        """检查是否为可疑的用户代理"""
        if not user_agent:
            return False
        
        user_agent_lower = user_agent.lower()
        return any(suspicious in user_agent_lower for suspicious in self.suspicious_user_agents)
    
    def validate_request_size(self, request: Request) -> bool:
        """验证请求大小"""
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                size = int(content_length)
                max_size = self.config.get("max_request_size", 10 * 1024 * 1024)  # 默认10MB
                return size <= max_size
            except ValueError:
                return False
        return True
    
    def check_request_headers(self, request: Request) -> List[str]:
        """检查请求头部安全性"""
        issues = []
        
        # 检查用户代理
        user_agent = request.headers.get("user-agent", "")
        if self.is_suspicious_user_agent(user_agent):
            issues.append(f"可疑的用户代理: {user_agent}")
        
        # 检查请求大小
        if not self.validate_request_size(request):
            issues.append("请求大小超过限制")
        
        # 检查Host头部
        host = request.headers.get("host", "")
        if host and not self.is_valid_host(host):
            issues.append(f"无效的Host头部: {host}")
        
        return issues
    
    def is_valid_host(self, host: str) -> bool:
        """验证Host头部"""
        # 这里可以配置允许的主机名
        allowed_hosts = self.config.get("allowed_hosts", ["localhost", "127.0.0.1"])
        
        # 移除端口号
        host_without_port = host.split(':')[0]
        
        return host_without_port in allowed_hosts or host_without_port.endswith('.local')
    
    def sanitize_input(self, data: Any) -> Any:
        """清理输入数据"""
        if isinstance(data, str):
            # 移除潜在的恶意字符
            data = re.sub(r'[<>"\']', '', data)
            # 限制长度
            max_length = self.config.get("max_input_length", 1000)
            if len(data) > max_length:
                data = data[:max_length]
        elif isinstance(data, dict):
            return {k: self.sanitize_input(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.sanitize_input(item) for item in data]
        
        return data
    
    def log_security_event(self, event_type: str, request: Request, details: str):
        """记录安全事件"""
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "")
        
        security_logger.warning(
            f"Security Event: {event_type} | "
            f"IP: {client_ip} | "
            f"Path: {request.url.path} | "
            f"Method: {request.method} | "
            f"User-Agent: {user_agent} | "
            f"Details: {details}"
        )
    
    async def dispatch(self, request: Request, call_next):
        """中间件主处理函数"""
        try:
            # 检查请求头部
            header_issues = self.check_request_headers(request)
            if header_issues:
                self.log_security_event("SUSPICIOUS_HEADERS", request, "; ".join(header_issues))
                # 对于严重的安全问题，直接拒绝请求
                if any("可疑的用户代理" in issue for issue in header_issues):
                    return JSONResponse(
                        status_code=status.HTTP_403_FORBIDDEN,
                        content={"error": "请求被拒绝", "message": "检测到可疑活动"}
                    )
            
            # 检查URL参数
            query_params = str(request.query_params)
            if self.detect_sql_injection(query_params) or self.detect_xss(query_params) or self.detect_path_traversal(query_params):
                self.log_security_event("MALICIOUS_QUERY", request, f"Query: {query_params}")
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "无效请求", "message": "请求参数包含非法内容"}
                )
            
            # 检查请求体（如果有）
            if request.method in ["POST", "PUT", "PATCH"]:
                try:
                    # 读取请求体
                    body = await request.body()
                    if body:
                        body_str = body.decode('utf-8', errors='ignore')
                        
                        # 检查请求体中的恶意内容
                        if (self.detect_sql_injection(body_str) or 
                            self.detect_xss(body_str) or 
                            self.detect_path_traversal(body_str)):
                            
                            self.log_security_event("MALICIOUS_BODY", request, f"Body length: {len(body_str)}")
                            return JSONResponse(
                                status_code=status.HTTP_400_BAD_REQUEST,
                                content={"error": "无效请求", "message": "请求内容包含非法字符"}
                            )
                        
                        # 重新设置请求体（因为已经读取过了）
                        async def receive():
                            return {"type": "http.request", "body": body}
                        
                        request._receive = receive
                
                except Exception:
                    # 如果读取请求体失败，继续处理
                    pass
            
            # 处理请求
            response = await call_next(request)
            
            # 添加安全头部
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
            
            return response
            
        except Exception as e:
            self.log_security_event("MIDDLEWARE_ERROR", request, str(e))
            raise e

def create_security_middleware(config: Dict[str, Any] = None):
    """创建安全中间件"""
    return SecurityMiddleware(None, config)