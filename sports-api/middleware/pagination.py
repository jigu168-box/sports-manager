"""
分页查询中间件
提供统一的分页查询支持
"""
from typing import Optional, Dict, Any, List
from fastapi import Query, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
import math


class PaginationParams(BaseModel):
    """分页参数模型"""
    page: int = 1
    page_size: int = 20
    sort_by: Optional[str] = None
    sort_order: str = "asc"  # asc 或 desc
    search: Optional[str] = None


class PaginationResult(BaseModel):
    """分页结果模型"""
    items: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class PaginationService:
    """分页服务类"""
    
    @staticmethod
    def get_pagination_params(
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(20, ge=1, le=100, description="每页数量"),
        sort_by: Optional[str] = Query(None, description="排序字段"),
        sort_order: str = Query("asc", pattern="^(asc|desc)$", description="排序方向"),
        search: Optional[str] = Query(None, description="搜索关键词")
    ) -> PaginationParams:
        """获取分页参数"""
        return PaginationParams(
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search
        )
    
    @staticmethod
    def paginate_query(
        db: Session,
        query,
        pagination: PaginationParams,
        model_class=None,
        search_fields: Optional[List[str]] = None
    ) -> PaginationResult:
        """
        对查询进行分页处理
        
        Args:
            db: 数据库会话
            query: SQLAlchemy查询对象
            pagination: 分页参数
            model_class: 模型类（用于排序）
            search_fields: 搜索字段列表
        """
        # 应用搜索过滤
        if pagination.search and search_fields and model_class:
            search_conditions = []
            for field in search_fields:
                if hasattr(model_class, field):
                    attr = getattr(model_class, field)
                    search_conditions.append(attr.ilike(f"%{pagination.search}%"))
            
            if search_conditions:
                from sqlalchemy import or_
                query = query.filter(or_(*search_conditions))
        
        # 应用排序
        if pagination.sort_by and model_class:
            if hasattr(model_class, pagination.sort_by):
                sort_attr = getattr(model_class, pagination.sort_by)
                if pagination.sort_order == "desc":
                    query = query.order_by(desc(sort_attr))
                else:
                    query = query.order_by(asc(sort_attr))
        
        # 计算总数
        total = query.count()
        
        # 计算分页信息
        total_pages = math.ceil(total / pagination.page_size)
        offset = (pagination.page - 1) * pagination.page_size
        
        # 获取分页数据
        items = query.offset(offset).limit(pagination.page_size).all()
        
        # 转换为字典格式
        items_dict = []
        for item in items:
            if hasattr(item, '__dict__'):
                item_dict = {k: v for k, v in item.__dict__.items() if not k.startswith('_')}
                items_dict.append(item_dict)
            else:
                items_dict.append(item)
        
        return PaginationResult(
            items=items_dict,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1
        )
    
    @staticmethod
    def validate_pagination_params(pagination: PaginationParams) -> None:
        """验证分页参数"""
        if pagination.page < 1:
            raise HTTPException(status_code=400, detail="页码必须大于0")
        
        if pagination.page_size < 1 or pagination.page_size > 100:
            raise HTTPException(status_code=400, detail="每页数量必须在1-100之间")
        
        if pagination.sort_order not in ["asc", "desc"]:
            raise HTTPException(status_code=400, detail="排序方向必须是asc或desc")


# 分页装饰器
def paginated_response(search_fields: Optional[List[str]] = None):
    """分页响应装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 这里可以添加通用的分页逻辑
            return func(*args, **kwargs)
        return wrapper
    return decorator