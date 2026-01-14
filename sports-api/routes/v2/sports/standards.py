#!/usr/bin/env python3
"""
国家标准版本管理API路由
National Standards Version Management API Routes

提供国家学生体质健康标准的版本控制、更新和迁移API接口
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Body
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional, List
from datetime import date, datetime
import logging

from database import get_db
from auth import get_current_user
from models import User
from services.national_standards_service import NationalStandardsService
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/standards", tags=["国家标准版本管理"])

# ==================== 请求模型 ====================

class CreateVersionRequest(BaseModel):
    """创建版本请求模型"""
    version_name: str = Field(..., description="版本名称")
    version_code: str = Field(..., description="版本代码")
    description: Optional[str] = Field(None, description="版本描述")
    release_date: date = Field(..., description="发布日期")
    effective_date: date = Field(..., description="生效日期")
    expiry_date: Optional[date] = Field(None, description="失效日期")
    parent_version_id: Optional[int] = Field(None, description="父版本ID")
    compatibility_notes: Optional[str] = Field(None, description="兼容性说明")
    migration_notes: Optional[str] = Field(None, description="迁移说明")
    authority: Optional[str] = Field("教育部", description="发布机构")
    document_number: Optional[str] = Field(None, description="文件编号")
    document_url: Optional[str] = Field(None, description="文件链接")

class CreateStandardItemRequest(BaseModel):
    """创建标准项目请求模型"""
    item_code: str = Field(..., description="项目代码")
    item_name: str = Field(..., description="项目名称")
    item_type: Optional[str] = Field("required", description="项目类型")
    grade: str = Field(..., description="年级")
    gender: str = Field(..., description="性别")
    age_range: Optional[str] = Field(None, description="年龄范围")
    unit: Optional[str] = Field(None, description="单位")
    min_value: Optional[float] = Field(None, description="最小值")
    max_value: Optional[float] = Field(None, description="最大值")
    test_method: Optional[str] = Field(None, description="测试方法")
    equipment_requirements: Optional[str] = Field(None, description="器材要求")
    scoring_criteria: Optional[Dict[str, Any]] = Field(None, description="评分标准")
    weight: Optional[float] = Field(1.0, description="权重")
    is_active: Optional[bool] = Field(True, description="是否启用")
    sort_order: Optional[int] = Field(0, description="排序")
    notes: Optional[str] = Field(None, description="备注")
    changes_from_previous: Optional[str] = Field(None, description="与上一版本的变化")

class CalculateScoreRequest(BaseModel):
    """计算成绩请求模型"""
    version_code: Optional[str] = Field(None, description="版本代码，不指定则使用默认版本")
    grade: str = Field(..., description="年级")
    gender: str = Field(..., description="性别")
    item_code: str = Field(..., description="项目代码")
    value: float = Field(..., description="测试值")
    height: Optional[float] = Field(None, description="身高(cm)")
    weight: Optional[float] = Field(None, description="体重(kg)")

# ==================== 版本管理API ====================

@router.post("/versions", response_model=Dict[str, Any])
async def create_version(
    request: CreateVersionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建新的标准版本
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        version = service.create_version(
            version_data=request.dict(),
            created_by=current_user.username
        )
        
        return {
            "success": True,
            "message": "创建版本成功",
            "data": {
                "id": version.id,
                "version_name": version.version_name,
                "version_code": version.version_code,
                "status": version.status,
                "created_at": version.created_at.isoformat()
            }
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建版本失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建版本失败: {str(e)}"
        )

@router.get("/versions", response_model=Dict[str, Any])
async def list_versions(
    status_filter: Optional[str] = Query(None, description="状态过滤"),
    limit: int = Query(50, description="限制数量"),
    offset: int = Query(0, description="偏移量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取版本列表
    """
    try:
        service = NationalStandardsService(db)
        versions = service.list_versions(
            status=status_filter,
            limit=limit,
            offset=offset
        )
        
        return {
            "success": True,
            "data": [
                {
                    "id": version.id,
                    "version_name": version.version_name,
                    "version_code": version.version_code,
                    "description": version.description,
                    "release_date": version.release_date.isoformat() if version.release_date else None,
                    "effective_date": version.effective_date.isoformat() if version.effective_date else None,
                    "expiry_date": version.expiry_date.isoformat() if version.expiry_date else None,
                    "status": version.status,
                    "is_default": version.is_default,
                    "authority": version.authority,
                    "document_number": version.document_number,
                    "created_at": version.created_at.isoformat()
                }
                for version in versions
            ],
            "total": len(versions),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"获取版本列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取版本列表失败: {str(e)}"
        )



@router.get("/versions/active")
async def get_active_version(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取当前激活的版本
    """
    try:
        service = NationalStandardsService(db)
        version = service.get_active_version()
        
        if not version:
            # 如果没有激活版本，返回默认版本
            version = service.get_default_version()
        
        if not version:
            return {
                "success": True,
                "data": None,
                "message": "暂无激活版本"
            }
        
        return {
            "success": True,
            "data": {
                "id": version.id,
                "version_name": version.version_name,
                "version_code": version.version_code,
                "description": version.description,
                "effective_date": version.effective_date.isoformat() if version.effective_date else None,
                "status": version.status,
                "is_default": version.is_default,
                "authority": version.authority
            }
        }
        
    except Exception as e:
        logger.error(f"获取激活版本失败: {str(e)}")
        return {
            "success": False,
            "message": f"获取激活版本失败: {str(e)}"
        }

@router.get("/versions/{version_id}", response_model=Dict[str, Any])
async def get_version(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取指定版本详情
    """
    try:
        service = NationalStandardsService(db)
        version = service.get_version(version_id)
        
        if not version:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="版本不存在"
            )
        
        # 获取版本的标准项目
        items = service.get_standard_items(version_id)
        
        # 简单返回项目列表，不进行分组
        return {
            "success": True,
            "data": {
                "version": {
                    "id": version.id,
                    "version_name": version.version_name,
                    "version_code": version.version_code,
                    "description": version.description,
                    "release_date": version.release_date.isoformat() if version.release_date else None,
                    "effective_date": version.effective_date.isoformat() if version.effective_date else None,
                    "expiry_date": version.expiry_date.isoformat() if version.expiry_date else None,
                    "status": version.status,
                    "is_default": version.is_default,
                    "authority": version.authority,
                    "document_number": version.document_number,
                    "document_url": version.document_url,
                    "compatibility_notes": version.compatibility_notes,
                    "migration_notes": version.migration_notes,
                    "created_by": version.created_by,
                    "created_at": version.created_at.isoformat()
                },
                "items_count": len(items),
                "items": items
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取版本详情失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取版本详情失败: {str(e)}"
        )

@router.post("/versions/{version_id}/activate", response_model=Dict[str, Any])
async def activate_version(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    激活指定版本
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        success = service.activate_version(version_id, current_user.username)
        
        if success:
            return {
                "success": True,
                "message": "激活版本成功"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="激活版本失败"
            )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"激活版本失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"激活版本失败: {str(e)}"
        )

@router.post("/versions/{version_id}/deprecate", response_model=Dict[str, Any])
async def deprecate_version(
    version_id: int,
    reason: str = Body(..., description="弃用原因"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    弃用指定版本
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        success = service.deprecate_version(version_id, current_user.username, reason)
        
        if success:
            return {
                "success": True,
                "message": "弃用版本成功"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="弃用版本失败"
            )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"弃用版本失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"弃用版本失败: {str(e)}"
        )

# ==================== 标准项目管理API ====================

@router.post("/versions/{version_id}/items", response_model=Dict[str, Any])
async def create_standard_item(
    version_id: int,
    request: CreateStandardItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建标准项目
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        item = service.create_standard_item(
            version_id=version_id,
            item_data=request.dict()
        )
        
        return {
            "success": True,
            "message": "创建标准项目成功",
            "data": {
                "id": item.id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "grade": item.grade,
                "gender": item.gender,
                "created_at": item.created_at.isoformat()
            }
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建标准项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建标准项目失败: {str(e)}"
        )

@router.put("/items/{item_id}", response_model=Dict[str, Any])
async def update_standard_item(
    item_id: int,
    request: CreateStandardItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新标准项目
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        # 先获取项目，确认存在
        existing_item = service.db.query(service.model).filter(
            service.model.id == item_id
        ).first()
        
        if not existing_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="项目不存在"
            )
        
        # 更新项目
        item = service.update_standard_item(item_id, request.dict())
        
        return {
            "success": True,
            "message": "更新标准项目成功",
            "data": {
                "id": item.id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "grade": item.grade,
                "gender": item.gender
            }
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新标准项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新标准项目失败: {str(e)}"
        )

@router.get("/versions/{version_id}/items", response_model=Dict[str, Any])
async def get_standard_items(
    version_id: int,
    grade: Optional[str] = Query(None, description="年级过滤"),
    gender: Optional[str] = Query(None, description="性别过滤"),
    item_type: Optional[str] = Query(None, description="项目类型过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取标准项目列表
    """
    try:
        service = NationalStandardsService(db)
        items = service.get_standard_items(
            version_id=version_id,
            grade=grade,
            gender=gender,
            item_type=item_type
        )
        
        return {
            "success": True,
            "data": [
                {
                    "id": item.id,
                    "item_code": item.item_code,
                    "item_name": item.item_name,
                    "item_type": item.item_type,
                    "grade": item.grade,
                    "gender": item.gender,
                    "unit": item.unit,
                    "min_value": float(item.min_value) if item.min_value is not None else None,
                    "max_value": float(item.max_value) if item.max_value is not None else None,
                    "scoring_criteria": item.scoring_criteria,
                    "weight": item.weight,
                    "is_active": item.is_active,
                    "sort_order": item.sort_order,
                    "notes": item.notes
                }
                for item in items
            ],
            "total": len(items)
        }
        
    except Exception as e:
        logger.error(f"获取标准项目失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取标准项目失败: {str(e)}"
        )

# ==================== 成绩计算API ====================

@router.post("/calculate", response_model=Dict[str, Any])
async def calculate_score(
    request: CalculateScoreRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    根据国家标准计算成绩
    """
    try:
        service = NationalStandardsService(db)
        
        # 确定使用的版本
        if request.version_code:
            version = service.get_version_by_code(request.version_code)
            if not version:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="指定版本不存在"
                )
        else:
            version = service.get_active_version() or service.get_default_version()
            if not version:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="没有可用的标准版本"
                )
        
        # 计算成绩
        result = service.calculate_score(
            version_id=version.id,
            grade=request.grade,
            gender=request.gender,
            item_code=request.item_code,
            value=request.value,
            height=request.height,
            weight=request.weight
        )
        
        return {
            "success": True,
            "data": {
                **result,
                "version_used": {
                    "id": version.id,
                    "version_name": version.version_name,
                    "version_code": version.version_code
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"计算成绩失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"计算成绩失败: {str(e)}"
        )

# ==================== 版本迁移API ====================

@router.post("/migrations", response_model=Dict[str, Any])
async def create_migration_plan(
    source_version_id: int = Body(..., description="源版本ID"),
    target_version_id: int = Body(..., description="目标版本ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建版本迁移计划
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        migration_record = service.create_migration_plan(
            source_version_id=source_version_id,
            target_version_id=target_version_id,
            executed_by=current_user.username
        )
        
        return {
            "success": True,
            "message": "创建迁移计划成功",
            "data": {
                "migration_id": migration_record.id,
                "source_version_id": migration_record.source_version_id,
                "target_version_id": migration_record.target_version_id,
                "migration_status": migration_record.migration_status,
                "created_at": migration_record.created_at.isoformat()
            }
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"创建迁移计划失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建迁移计划失败: {str(e)}"
        )

@router.post("/migrations/{migration_id}/execute", response_model=Dict[str, Any])
async def execute_migration(
    migration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    执行版本迁移
    
    需要管理员权限
    """
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限"
            )
        
        service = NationalStandardsService(db)
        success = service.execute_migration(migration_id)
        
        if success:
            return {
                "success": True,
                "message": "执行迁移成功"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="执行迁移失败"
            )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"执行迁移失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"执行迁移失败: {str(e)}"
        )

# ==================== 向后兼容性API ====================

@router.get("/versions/{version_id}/compatibility", response_model=Dict[str, Any])
async def get_compatible_versions(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取兼容版本列表
    """
    try:
        service = NationalStandardsService(db)
        compatible_versions = service.get_compatible_versions(version_id)
        
        return {
            "success": True,
            "data": compatible_versions
        }
        
    except Exception as e:
        logger.error(f"获取兼容版本失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取兼容版本失败: {str(e)}"
        )

@router.get("/compatibility/check", response_model=Dict[str, Any])
async def check_backward_compatibility(
    old_version_code: str = Query(..., description="旧版本代码"),
    new_version_code: str = Query(..., description="新版本代码"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    检查向后兼容性
    """
    try:
        service = NationalStandardsService(db)
        compatibility = service.check_backward_compatibility(old_version_code, new_version_code)
        
        return {
            "success": True,
            "data": compatibility
        }
        
    except Exception as e:
        logger.error(f"检查向后兼容性失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"检查向后兼容性失败: {str(e)}"
        )

@router.get("/versions/{version_id}/export", response_model=Dict[str, Any])
async def export_version_data(
    version_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    导出版本数据
    """
    try:
        service = NationalStandardsService(db)
        export_data = service.export_version_data(version_id)
        
        return {
            "success": True,
            "data": export_data
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"导出版本数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出版本数据失败: {str(e)}"
        )

# ==================== 辅助函数 ====================

def _group_items_by_grade(items):
    """按年级分组项目"""
    grouped = {}
    for item in items:
        grade = item.grade
        if grade not in grouped:
            grouped[grade] = {"男": [], "女": []}
        
        gender = item.gender
        if gender in grouped[grade]:
            grouped[grade][gender].append({
                "item_code": item.item_code,
                "item_name": item.item_name,
                "item_type": item.item_type,
                "unit": item.unit,
                "weight": item.weight
            })
    
    return grouped