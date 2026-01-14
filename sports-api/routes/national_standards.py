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
                version_id = latest_version.id if latest_version else 2
        
        # 构建查询条件
        filters = [NationalStandardItem.version_id == version_id]
        if grade:
            filters.append(NationalStandardItem.grade == grade)
        if gender:
            filters.append(NationalStandardItem.gender == gender)
        
        # 查询测试项目
        items = db.query(NationalStandardItem).filter(
            and_(*filters)
        ).order_by(
            NationalStandardItem.grade,
            NationalStandardItem.gender,
            NationalStandardItem.sort_order
        ).all()
        
        # 转换为字典格式
        items_data = []
        for item in items:
            # 解析JSON字段
            scoring_criteria = item.scoring_criteria
            if isinstance(scoring_criteria, str):
                try:
                    scoring_criteria = json.loads(scoring_criteria)
                except:
                    scoring_criteria = {}
            
            items_data.append({
                "id": item.id,
                "version_id": item.version_id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "item_type": item.item_type,
                "grade": item.grade,
                "gender": item.gender,
                "age_range": item.age_range,
                "unit": item.unit,
                "min_value": float(item.min_value) if item.min_value else None,
                "max_value": float(item.max_value) if item.max_value else None,
                "test_method": item.test_method,
                "equipment_requirements": item.equipment_requirements,
                "scoring_criteria": scoring_criteria,
                "weight": float(item.weight) if item.weight else 0,
                "is_active": item.is_active,
                "sort_order": item.sort_order,
                "notes": item.notes,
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
        
        # 解析JSON字段
        scoring_criteria = item.scoring_criteria
        if isinstance(scoring_criteria, str):
            try:
                scoring_criteria = json.loads(scoring_criteria)
            except:
                scoring_criteria = {}
        
        return {
            "success": True,
            "message": "获取测试项目成功",
            "data": {
                "id": item.id,
                "version_id": item.version_id,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "item_type": item.item_type,
                "grade": item.grade,
                "gender": item.gender,
                "age_range": item.age_range,
                "unit": item.unit,
                "test_method": item.test_method,
                "equipment_requirements": item.equipment_requirements,
                "scoring_criteria": scoring_criteria,
                "weight": float(item.weight) if item.weight else 0,
                "is_active": item.is_active,
                "sort_order": item.sort_order,
                "notes": item.notes,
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
        if "weight" in item_data:
            item.weight = item_data["weight"]
        if "unit" in item_data:
            item.unit = item_data["unit"]
        if "test_method" in item_data:
            item.test_method = item_data["test_method"]
        if "equipment_requirements" in item_data:
            item.equipment_requirements = item_data["equipment_requirements"]
        if "scoring_criteria" in item_data:
            # 确保评分标准是JSON字符串
            criteria = item_data["scoring_criteria"]
            if isinstance(criteria, dict):
                item.scoring_criteria = json.dumps(criteria, ensure_ascii=False)
            else:
                item.scoring_criteria = criteria
        if "sort_order" in item_data:
            item.sort_order = item_data["sort_order"]
        if "notes" in item_data:
            item.notes = item_data["notes"]
        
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
            version_id = default_version.id if default_version else 2
        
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
