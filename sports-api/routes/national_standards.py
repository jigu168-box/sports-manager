"""
国家体质健康标准测试项目API路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
import json
from datetime import datetime

from database import get_db
from models_national_standards import NationalStandardVersion, NationalStandardItem

router = APIRouter(prefix="/api/national-standards", tags=["national_standards"])


@router.get("/items")
async def get_test_items(
    grade: Optional[str] = Query(None, description="年级筛选"),
    gender: Optional[str] = Query(None, description="性别筛选"),
    version_id: Optional[int] = Query(None, description="版本ID"),
    db: Session = Depends(get_db)
):
    """
    获取测试项目列表
    """
    try:
        # 如果没有指定版本，使用默认版本
        if not version_id:
            default_version = db.query(NationalStandardVersion).filter(
                NationalStandardVersion.is_default == True
            ).first()
            if default_version:
                version_id = default_version.id
            else:
                # 如果没有默认版本，使用最新版本
                latest_version = db.query(NationalStandardVersion).order_by(
                    NationalStandardVersion.id.desc()
                ).first()
                version_id = latest_version.id if latest_version else 1  # 改为1
        
        # 构建查询条件
        filters = [NationalStandardItem.version_id == version_id]
        if grade:
            filters.append(NationalStandardItem.grade == grade)
        if gender:
            filters.append(NationalStandardItem.gender == gender)
        
        # 查询测试项目，按照display_order排序
        items = db.query(NationalStandardItem).filter(
            and_(*filters)
        ).order_by(
            NationalStandardItem.display_order,
            NationalStandardItem.item_code
        ).all()
        
        # 转换为字典格式
        items_data = []
        for item in items:
            # 解析JSON字段 - 使用scoring_table字段
            scoring_table = item.scoring_table
            if isinstance(scoring_table, str):
                try:
                    scoring_table = json.loads(scoring_table)
                except:
                    scoring_table = {}
            
            items_data.append({
                "id": item.id,
                "version_id": item.version_id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "grade": item.grade,
                "gender": item.gender,
                "scoring_table": scoring_table,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None
            })
        
        return {
            "success": True,
            "message": "获取测试项目成功",
            "data": {
                "items": items_data,
                "total": len(items_data),
                "version_id": version_id
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试项目失败: {str(e)}")



@router.get("/items/{item_id}")
async def get_test_item(
    item_id: int,
    db: Session = Depends(get_db)
):
    """
    获取单个测试项目详情
    """
    try:
        item = db.query(NationalStandardItem).filter(
            NationalStandardItem.id == item_id
        ).first()
        
        if not item:
            raise HTTPException(status_code=404, detail="测试项目不存在")
        
        # 解析JSON字段 - 使用scoring_table字段
        scoring_table = item.scoring_table
        if isinstance(scoring_table, str):
            try:
                scoring_table = json.loads(scoring_table)
            except:
                scoring_table = {}
        
        return {
            "success": True,
            "message": "获取测试项目成功",
            "data": {
                "id": item.id,
                "version_id": item.version_id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "grade": item.grade,
                "gender": item.gender,
                "scoring_table": scoring_table,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试项目失败: {str(e)}")


@router.put("/items/{item_id}")
async def update_test_item(
    item_id: int,
    item_data: dict,
    db: Session = Depends(get_db)
):
    """
    更新测试项目
    """
    try:
        item = db.query(NationalStandardItem).filter(
            NationalStandardItem.id == item_id
        ).first()
        
        if not item:
            raise HTTPException(status_code=404, detail="测试项目不存在")
        
        # 更新字段
        if "scoring_table" in item_data:
            # 确保评分表是JSON字符串
            table = item_data["scoring_table"]
            if isinstance(table, dict):
                item.scoring_table = json.dumps(table, ensure_ascii=False)
            else:
                item.scoring_table = table
        
        item.updated_at = datetime.now()
        
        db.commit()
        db.refresh(item)
        
        return {
            "success": True,
            "message": "更新测试项目成功",
            "data": {
                "id": item.id,
                "item_name": item.item_name
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新测试项目失败: {str(e)}")


@router.get("/versions")
async def get_versions(db: Session = Depends(get_db)):
    """
    获取所有版本列表
    """
    try:
        versions = db.query(NationalStandardVersion).order_by(
            NationalStandardVersion.effective_date.desc()
        ).all()
        
        versions_data = []
        for version in versions:
            versions_data.append({
                "id": version.id,
                "version_name": version.version_name,
                "version_code": version.version_code,
                "description": version.description,
                "release_date": version.release_date.isoformat() if version.release_date else None,
                "effective_date": version.effective_date.isoformat() if version.effective_date else None,
                "status": version.status,
                "is_default": version.is_default
            })
        
        return {
            "success": True,
            "message": "获取版本列表成功",
            "data": {
                "versions": versions_data,
                "total": len(versions_data)
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取版本列表失败: {str(e)}")


@router.get("/versions/active")
async def get_active_version(db: Session = Depends(get_db)):
    """
    获取当前激活的版本
    """
    try:
        # 查找默认版本
        active_version = db.query(NationalStandardVersion).filter(
            NationalStandardVersion.is_default == True
        ).first()
        
        if not active_version:
            # 如果没有默认版本，使用最新版本
            active_version = db.query(NationalStandardVersion).order_by(
                NationalStandardVersion.id.desc()
            ).first()
        
        if not active_version:
            raise HTTPException(status_code=404, detail="未找到任何版本")
        
        return {
            "success": True,
            "message": "获取激活版本成功",
            "data": {
                "id": active_version.id,
                "version_name": active_version.version_name,
                "version_code": active_version.version_code,
                "description": active_version.description,
                "release_date": active_version.release_date.isoformat() if active_version.release_date else None,
                "effective_date": active_version.effective_date.isoformat() if active_version.effective_date else None,
                "status": active_version.status,
                "is_default": active_version.is_default
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取激活版本失败: {str(e)}")


@router.get("/versions/{version_id}/items")
async def get_version_items(
    version_id: int,
    grade: Optional[str] = Query(None, description="年级筛选"),
    gender: Optional[str] = Query(None, description="性别筛选"),
    db: Session = Depends(get_db)
):
    """
    获取指定版本的测试项目
    """
    try:
        # 构建查询条件
        filters = [NationalStandardItem.version_id == version_id]
        if grade:
            filters.append(NationalStandardItem.grade == grade)
        if gender:
            filters.append(NationalStandardItem.gender == gender)
        
        # 查询测试项目
        items = db.query(NationalStandardItem).filter(
            and_(*filters)
        ).order_by(NationalStandardItem.item_code).all()
        
        items_data = []
        for item in items:
            scoring_table = None
            if item.scoring_table:
                try:
                    scoring_table = json.loads(item.scoring_table) if isinstance(item.scoring_table, str) else item.scoring_table
                except:
                    scoring_table = item.scoring_table
            
            items_data.append({
                "id": item.id,
                "version_id": item.version_id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "grade": item.grade,
                "gender": item.gender,
                "scoring_table": scoring_table,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None
            })
        
        return {
            "success": True,
            "message": "获取测试项目成功",
            "data": items_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试项目失败: {str(e)}")


@router.get("/statistics")
async def get_statistics(
    version_id: Optional[int] = Query(None, description="版本ID"),
    db: Session = Depends(get_db)
):
    """
    获取测试项目统计信息
    """
    try:
        # 如果没有指定版本，使用默认版本
        if not version_id:
            default_version = db.query(NationalStandardVersion).filter(
                NationalStandardVersion.is_default == True
            ).first()
            version_id = default_version.id if default_version else 1
        
        # 统计各年级的项目数量
        from sqlalchemy import func
        
        stats = db.query(
            NationalStandardItem.grade,
            NationalStandardItem.gender,
            func.count(NationalStandardItem.id).label('count')
        ).filter(
            NationalStandardItem.version_id == version_id
        ).group_by(
            NationalStandardItem.grade,
            NationalStandardItem.gender
        ).all()
        
        # 组织统计数据
        statistics = {}
        for grade, gender, count in stats:
            if grade not in statistics:
                statistics[grade] = {"total": 0, "male": 0, "female": 0}
            statistics[grade]["total"] += count
            if gender == "男":
                statistics[grade]["male"] = count
            elif gender == "女":
                statistics[grade]["female"] = count
        
        return {
            "success": True,
            "message": "获取统计信息成功",
            "data": {
                "statistics": statistics,
                "version_id": version_id
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")
