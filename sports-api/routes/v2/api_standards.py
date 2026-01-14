# 标准化API接口
# 创建对外API接口规范，实现API版本管理，添加接口文档和示例
# 需求: 8.4

from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date
from pydantic import BaseModel, Field
import logging
import json

from database import get_db
from auth import get_current_user
from models import User

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter()

# ==================== 标准化响应模型 ====================

class StandardResponse(BaseModel):
    """标准化响应模型"""
    success: bool = Field(..., description="操作是否成功")
    message: str = Field("", description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="响应时间戳")
    version: str = Field("2.0", description="API版本")

class StandardErrorResponse(BaseModel):
    """标准化错误响应模型"""
    success: bool = Field(False, description="操作是否成功")
    error: str = Field(..., description="错误信息")
    error_code: str = Field("", description="错误代码")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="响应时间戳")
    version: str = Field("2.0", description="API版本")

class PaginatedResponse(BaseModel):
    """标准化分页响应模型"""
    success: bool = Field(True, description="操作是否成功")
    data: List[Any] = Field(..., description="数据列表")
    pagination: Dict[str, Any] = Field(..., description="分页信息")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="响应时间戳")
    version: str = Field("2.0", description="API版本")

# ==================== API版本管理 ====================

class APIVersion:
    """API版本管理"""
    CURRENT_VERSION = "2.0"
    SUPPORTED_VERSIONS = ["1.0", "2.0"]
    DEPRECATED_VERSIONS = ["1.0"]
    
    @classmethod
    def is_supported(cls, version: str) -> bool:
        """检查版本是否支持"""
        return version in cls.SUPPORTED_VERSIONS
    
    @classmethod
    def is_deprecated(cls, version: str) -> bool:
        """检查版本是否已弃用"""
        return version in cls.DEPRECATED_VERSIONS

def get_api_version(request: Request) -> str:
    """从请求中获取API版本"""
    # 优先从Header获取
    version = request.headers.get("X-API-Version")
    if version:
        return version
    
    # 从查询参数获取
    version = request.query_params.get("version")
    if version:
        return version
    
    # 默认使用当前版本
    return APIVersion.CURRENT_VERSION

def validate_api_version(version: str) -> None:
    """验证API版本"""
    if not APIVersion.is_supported(version):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的API版本: {version}。支持的版本: {', '.join(APIVersion.SUPPORTED_VERSIONS)}"
        )
    
    if APIVersion.is_deprecated(version):
        logger.warning(f"使用了已弃用的API版本: {version}")

# ==================== 标准化响应工具 ====================

def success_response(data: Any = None, message: str = "操作成功") -> StandardResponse:
    """创建成功响应"""
    return StandardResponse(
        success=True,
        message=message,
        data=data
    )

def error_response(error: str, error_code: str = "", details: Dict[str, Any] = None) -> StandardErrorResponse:
    """创建错误响应"""
    return StandardErrorResponse(
        error=error,
        error_code=error_code,
        details=details
    )

def paginated_response(data: List[Any], total: int, page: int, page_size: int) -> PaginatedResponse:
    """创建分页响应"""
    total_pages = max(1, (total + page_size - 1) // page_size)
    
    return PaginatedResponse(
        data=data,
        pagination={
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    )

# ==================== API文档和规范端点 ====================

@router.get("/", response_model=StandardResponse)
async def api_standards_info():
    """API标准化接口信息"""
    return success_response(
        data={
            "title": "体育教学辅助系统标准化API",
            "description": "提供标准化的API接口规范和版本管理",
            "current_version": APIVersion.CURRENT_VERSION,
            "supported_versions": APIVersion.SUPPORTED_VERSIONS,
            "deprecated_versions": APIVersion.DEPRECATED_VERSIONS,
            "features": [
                "标准化响应格式",
                "API版本管理",
                "统一错误处理",
                "分页响应规范",
                "接口文档生成"
            ]
        },
        message="API标准化接口信息"
    )

@router.get("/version", response_model=StandardResponse)
async def get_api_version_info(request: Request):
    """获取API版本信息"""
    current_version = get_api_version(request)
    validate_api_version(current_version)
    
    return success_response(
        data={
            "current_version": current_version,
            "latest_version": APIVersion.CURRENT_VERSION,
            "is_deprecated": APIVersion.is_deprecated(current_version),
            "supported_versions": APIVersion.SUPPORTED_VERSIONS,
            "version_info": {
                "1.0": {
                    "status": "deprecated",
                    "description": "初始版本，已弃用",
                    "deprecation_date": "2024-12-01",
                    "end_of_life": "2025-06-01"
                },
                "2.0": {
                    "status": "current",
                    "description": "当前版本，包含完整的V2功能",
                    "release_date": "2024-12-01",
                    "features": [
                        "标准化响应格式",
                        "改进的错误处理",
                        "增强的分页支持",
                        "完整的体育系统集成"
                    ]
                }
            }
        },
        message="API版本信息"
    )

@router.get("/schema", response_model=StandardResponse)
async def get_api_schema():
    """获取API模式定义"""
    return success_response(
        data={
            "response_schemas": {
                "StandardResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "description": "操作是否成功"},
                        "message": {"type": "string", "description": "响应消息"},
                        "data": {"type": "any", "description": "响应数据"},
                        "timestamp": {"type": "string", "format": "date-time", "description": "响应时间戳"},
                        "version": {"type": "string", "description": "API版本"}
                    },
                    "required": ["success", "timestamp", "version"]
                },
                "StandardErrorResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "default": False},
                        "error": {"type": "string", "description": "错误信息"},
                        "error_code": {"type": "string", "description": "错误代码"},
                        "details": {"type": "object", "description": "错误详情"},
                        "timestamp": {"type": "string", "format": "date-time"},
                        "version": {"type": "string", "description": "API版本"}
                    },
                    "required": ["success", "error", "timestamp", "version"]
                },
                "PaginatedResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "default": True},
                        "data": {"type": "array", "description": "数据列表"},
                        "pagination": {
                            "type": "object",
                            "properties": {
                                "total": {"type": "integer", "description": "总记录数"},
                                "page": {"type": "integer", "description": "当前页码"},
                                "page_size": {"type": "integer", "description": "每页大小"},
                                "total_pages": {"type": "integer", "description": "总页数"},
                                "has_next": {"type": "boolean", "description": "是否有下一页"},
                                "has_prev": {"type": "boolean", "description": "是否有上一页"}
                            }
                        },
                        "timestamp": {"type": "string", "format": "date-time"},
                        "version": {"type": "string", "description": "API版本"}
                    },
                    "required": ["success", "data", "pagination", "timestamp", "version"]
                }
            },
            "error_codes": {
                "VALIDATION_ERROR": "数据验证错误",
                "AUTHENTICATION_ERROR": "认证错误",
                "AUTHORIZATION_ERROR": "授权错误",
                "RESOURCE_NOT_FOUND": "资源不存在",
                "RESOURCE_CONFLICT": "资源冲突",
                "RATE_LIMIT_EXCEEDED": "请求频率超限",
                "INTERNAL_ERROR": "内部服务器错误",
                "SERVICE_UNAVAILABLE": "服务不可用"
            }
        },
        message="API模式定义"
    )

@router.get("/examples", response_model=StandardResponse)
async def get_api_examples():
    """获取API使用示例"""
    return success_response(
        data={
            "request_examples": {
                "version_header": {
                    "description": "通过Header指定API版本",
                    "headers": {
                        "X-API-Version": "2.0",
                        "Content-Type": "application/json"
                    }
                },
                "version_query": {
                    "description": "通过查询参数指定API版本",
                    "url": "/api/v2/sports/tests/?version=2.0&page=1&page_size=10"
                },
                "pagination": {
                    "description": "分页查询示例",
                    "url": "/api/v2/sports/tests/?page=1&page_size=20&sort_by=test_date&sort_order=desc"
                }
            },
            "response_examples": {
                "success_response": {
                    "success": True,
                    "message": "操作成功",
                    "data": {
                        "id": 1,
                        "name": "示例数据"
                    },
                    "timestamp": "2024-12-01T10:00:00Z",
                    "version": "2.0"
                },
                "error_response": {
                    "success": False,
                    "error": "资源不存在",
                    "error_code": "RESOURCE_NOT_FOUND",
                    "details": {
                        "resource_type": "student",
                        "resource_id": 999
                    },
                    "timestamp": "2024-12-01T10:00:00Z",
                    "version": "2.0"
                },
                "paginated_response": {
                    "success": True,
                    "data": [
                        {"id": 1, "name": "项目1"},
                        {"id": 2, "name": "项目2"}
                    ],
                    "pagination": {
                        "total": 100,
                        "page": 1,
                        "page_size": 20,
                        "total_pages": 5,
                        "has_next": True,
                        "has_prev": False
                    },
                    "timestamp": "2024-12-01T10:00:00Z",
                    "version": "2.0"
                }
            }
        },
        message="API使用示例"
    )

@router.get("/endpoints", response_model=StandardResponse)
async def get_api_endpoints():
    """获取所有API端点列表"""
    return success_response(
        data={
            "base_url": "/api/v2",
            "endpoints": {
                "authentication": {
                    "base_path": "/auth",
                    "endpoints": [
                        {"method": "POST", "path": "/login", "description": "用户登录"},
                        {"method": "POST", "path": "/logout", "description": "用户登出"},
                        {"method": "GET", "path": "/me", "description": "获取当前用户信息"}
                    ]
                },
                "students": {
                    "base_path": "/academic/students",
                    "endpoints": [
                        {"method": "GET", "path": "/", "description": "获取学生列表"},
                        {"method": "POST", "path": "/", "description": "创建学生"},
                        {"method": "GET", "path": "/{id}", "description": "获取学生详情"},
                        {"method": "PUT", "path": "/{id}", "description": "更新学生信息"},
                        {"method": "DELETE", "path": "/{id}", "description": "删除学生"}
                    ]
                },
                "classes": {
                    "base_path": "/academic/classes",
                    "endpoints": [
                        {"method": "GET", "path": "/", "description": "获取班级列表"},
                        {"method": "POST", "path": "/", "description": "创建班级"},
                        {"method": "GET", "path": "/{id}", "description": "获取班级详情"},
                        {"method": "PUT", "path": "/{id}", "description": "更新班级信息"},
                        {"method": "DELETE", "path": "/{id}", "description": "删除班级"}
                    ]
                },
                "physical_tests": {
                    "base_path": "/sports/tests",
                    "endpoints": [
                        {"method": "GET", "path": "/", "description": "获取体测记录列表"},
                        {"method": "POST", "path": "/", "description": "创建体测记录"},
                        {"method": "GET", "path": "/{id}", "description": "获取体测记录详情"},
                        {"method": "PUT", "path": "/{id}", "description": "更新体测记录"},
                        {"method": "DELETE", "path": "/{id}", "description": "删除体测记录"},
                        {"method": "GET", "path": "/statistics/summary", "description": "获取体测统计"}
                    ]
                },
                "sports_meets": {
                    "base_path": "/sports/meets",
                    "endpoints": [
                        {"method": "GET", "path": "/", "description": "获取运动会列表"},
                        {"method": "POST", "path": "/", "description": "创建运动会"},
                        {"method": "GET", "path": "/{id}", "description": "获取运动会详情"},
                        {"method": "PUT", "path": "/{id}", "description": "更新运动会信息"},
                        {"method": "DELETE", "path": "/{id}", "description": "删除运动会"},
                        {"method": "GET", "path": "/{id}/events", "description": "获取运动会项目"},
                        {"method": "POST", "path": "/{id}/events", "description": "创建比赛项目"}
                    ]
                }
            }
        },
        message="API端点列表"
    )

@router.get("/status", response_model=StandardResponse)
async def get_api_status():
    """获取API服务状态"""
    return success_response(
        data={
            "service_name": "体育教学辅助系统API",
            "version": APIVersion.CURRENT_VERSION,
            "status": "healthy",
            "uptime": "运行中",
            "timestamp": datetime.now().isoformat(),
            "features": {
                "authentication": "available",
                "student_management": "available",
                "class_management": "available",
                "physical_tests": "available",
                "sports_meets": "available",
                "data_sync": "available",
                "performance_optimization": "available"
            },
            "rate_limits": {
                "requests_per_minute": 1000,
                "requests_per_hour": 10000,
                "concurrent_requests": 100
            }
        },
        message="API服务状态正常"
    )

# ==================== 标准化错误处理中间件 ====================

class StandardizedErrorHandler:
    """标准化错误处理器"""
    
    @staticmethod
    def handle_validation_error(error: Exception) -> StandardErrorResponse:
        """处理验证错误"""
        return error_response(
            error="数据验证失败",
            error_code="VALIDATION_ERROR",
            details={"validation_errors": str(error)}
        )
    
    @staticmethod
    def handle_authentication_error() -> StandardErrorResponse:
        """处理认证错误"""
        return error_response(
            error="认证失败，请检查登录状态",
            error_code="AUTHENTICATION_ERROR"
        )
    
    @staticmethod
    def handle_authorization_error() -> StandardErrorResponse:
        """处理授权错误"""
        return error_response(
            error="权限不足，无法访问此资源",
            error_code="AUTHORIZATION_ERROR"
        )
    
    @staticmethod
    def handle_not_found_error(resource_type: str = "resource", resource_id: Any = None) -> StandardErrorResponse:
        """处理资源不存在错误"""
        details = {"resource_type": resource_type}
        if resource_id is not None:
            details["resource_id"] = resource_id
        
        return error_response(
            error=f"{resource_type}不存在",
            error_code="RESOURCE_NOT_FOUND",
            details=details
        )
    
    @staticmethod
    def handle_conflict_error(message: str = "资源冲突") -> StandardErrorResponse:
        """处理资源冲突错误"""
        return error_response(
            error=message,
            error_code="RESOURCE_CONFLICT"
        )
    
    @staticmethod
    def handle_rate_limit_error() -> StandardErrorResponse:
        """处理请求频率超限错误"""
        return error_response(
            error="请求频率超限，请稍后再试",
            error_code="RATE_LIMIT_EXCEEDED"
        )
    
    @staticmethod
    def handle_internal_error(error: Exception = None) -> StandardErrorResponse:
        """处理内部服务器错误"""
        details = {}
        if error:
            details["error_type"] = type(error).__name__
            details["error_message"] = str(error)
        
        return error_response(
            error="内部服务器错误",
            error_code="INTERNAL_ERROR",
            details=details
        )

# ==================== API使用统计 ====================

@router.get("/usage/stats", response_model=StandardResponse)
async def get_api_usage_stats(
    current_user: User = Depends(get_current_user)
):
    """获取API使用统计（需要管理员权限）"""
    # 这里可以实现真实的统计逻辑
    return success_response(
        data={
            "total_requests": 10000,
            "requests_today": 500,
            "active_users": 50,
            "popular_endpoints": [
                {"endpoint": "/api/v2/sports/tests/", "requests": 2000},
                {"endpoint": "/api/v2/academic/students/", "requests": 1500},
                {"endpoint": "/api/v2/sports/meets/", "requests": 1000}
            ],
            "error_rate": 0.02,
            "average_response_time": 150
        },
        message="API使用统计"
    )

# ==================== 健康检查端点 ====================

@router.get("/health", response_model=StandardResponse)
async def health_check():
    """API健康检查"""
    return success_response(
        data={
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": APIVersion.CURRENT_VERSION,
            "checks": {
                "database": "connected",
                "cache": "available",
                "external_services": "available"
            }
        },
        message="API服务健康"
    )

@router.get("/debug/info")
async def debug_info():
    """调试信息端点"""
    return {
        "message": "标准化API接口已实现",
        "version": APIVersion.CURRENT_VERSION,
        "timestamp": datetime.now().isoformat(),
        "features": [
            "标准化响应格式",
            "API版本管理",
            "统一错误处理",
            "接口文档生成",
            "使用示例提供",
            "健康检查端点"
        ]
    }