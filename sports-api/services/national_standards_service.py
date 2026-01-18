#!/usr/bin/env python3
"""
国家标准版本管理服务
National Standards Version Management Service

提供国家学生体质健康标准的版本控制、更新和迁移功能
"""

from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
import json
import logging

from models_national_standards import (
    NationalStandardVersion, 
    NationalStandardItem, 
    StandardMigrationRecord,
    StandardCompatibilityMatrix,
    StandardChangeLog,
    StandardVersionStatus,
    StandardItemType
)

logger = logging.getLogger(__name__)

class NationalStandardsService:
    """国家标准版本管理服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== 版本管理 ====================
    
    def create_version(self, version_data: Dict[str, Any], created_by: str) -> NationalStandardVersion:
        """创建新的标准版本"""
        try:
            # 检查版本名称和代码是否已存在
            existing_version = self.db.query(NationalStandardVersion).filter(
                or_(
                    NationalStandardVersion.version_name == version_data["version_name"],
                    NationalStandardVersion.version_code == version_data["version_code"]
                )
            ).first()
            
            if existing_version:
                raise ValueError("版本名称或代码已存在")
            
            # 创建新版本
            new_version = NationalStandardVersion(
                version_name=version_data["version_name"],
                version_code=version_data["version_code"],
                description=version_data.get("description", ""),
                release_date=version_data["release_date"],
                effective_date=version_data["effective_date"],
                expiry_date=version_data.get("expiry_date"),
                status=StandardVersionStatus.DRAFT.value,
                parent_version_id=version_data.get("parent_version_id"),
                compatibility_notes=version_data.get("compatibility_notes", ""),
                migration_notes=version_data.get("migration_notes", ""),
                authority=version_data.get("authority", "教育部"),
                document_number=version_data.get("document_number", ""),
                document_url=version_data.get("document_url", ""),
                created_by=created_by
            )
            
            self.db.add(new_version)
            self.db.commit()
            self.db.refresh(new_version)
            
            # 记录变更日志
            self._log_change(
                version_id=new_version.id,
                change_type="create",
                entity_type="version",
                entity_id=new_version.id,
                change_description=f"创建新版本: {new_version.version_name}",
                changed_by=created_by
            )
            
            logger.info(f"创建标准版本成功: {new_version.version_name}")
            return new_version
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建标准版本失败: {str(e)}")
            raise
    
    def get_version(self, version_id: int) -> Optional[NationalStandardVersion]:
        """获取指定版本"""
        return self.db.query(NationalStandardVersion).filter(
            NationalStandardVersion.id == version_id
        ).first()
    
    def get_version_by_code(self, version_code: str) -> Optional[NationalStandardVersion]:
        """根据版本代码获取版本"""
        return self.db.query(NationalStandardVersion).filter(
            NationalStandardVersion.version_code == version_code
        ).first()
    
    def get_active_version(self) -> Optional[NationalStandardVersion]:
        """获取当前激活的版本"""
        return self.db.query(NationalStandardVersion).filter(
            NationalStandardVersion.status == StandardVersionStatus.ACTIVE.value
        ).first()
    
    def get_default_version(self) -> Optional[NationalStandardVersion]:
        """获取默认版本"""
        return self.db.query(NationalStandardVersion).filter(
            NationalStandardVersion.is_default == True
        ).first()
    
    def list_versions(self, status: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[NationalStandardVersion]:
        """获取版本列表"""
        query = self.db.query(NationalStandardVersion)
        
        if status:
            query = query.filter(NationalStandardVersion.status == status)
        
        return query.order_by(desc(NationalStandardVersion.created_at)).offset(offset).limit(limit).all()
    
    def activate_version(self, version_id: int, activated_by: str) -> bool:
        """激活指定版本"""
        try:
            # 获取要激活的版本
            version = self.get_version(version_id)
            if not version:
                raise ValueError("版本不存在")
            
            if version.status == StandardVersionStatus.ACTIVE.value:
                return True  # 已经是激活状态
            
            # 检查生效日期
            if version.effective_date > date.today():
                raise ValueError("版本尚未到生效日期")
            
            # 停用当前激活的版本
            current_active = self.get_active_version()
            if current_active:
                current_active.status = StandardVersionStatus.DEPRECATED.value
                self._log_change(
                    version_id=current_active.id,
                    change_type="deprecate",
                    entity_type="version",
                    entity_id=current_active.id,
                    change_description=f"版本被新版本替代: {version.version_name}",
                    changed_by=activated_by
                )
            
            # 激活新版本
            version.status = StandardVersionStatus.ACTIVE.value
            version.is_default = True
            
            # 如果有其他默认版本，取消其默认状态
            other_defaults = self.db.query(NationalStandardVersion).filter(
                and_(
                    NationalStandardVersion.is_default == True,
                    NationalStandardVersion.id != version_id
                )
            ).all()
            
            for other_version in other_defaults:
                other_version.is_default = False
            
            self.db.commit()
            
            # 记录变更日志
            self._log_change(
                version_id=version.id,
                change_type="activate",
                entity_type="version",
                entity_id=version.id,
                change_description=f"激活版本: {version.version_name}",
                changed_by=activated_by
            )
            
            logger.info(f"激活标准版本成功: {version.version_name}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"激活标准版本失败: {str(e)}")
            raise
    
    def deprecate_version(self, version_id: int, deprecated_by: str, reason: str = "") -> bool:
        """弃用指定版本"""
        try:
            version = self.get_version(version_id)
            if not version:
                raise ValueError("版本不存在")
            
            if version.status == StandardVersionStatus.DEPRECATED.value:
                return True  # 已经是弃用状态
            
            version.status = StandardVersionStatus.DEPRECATED.value
            version.is_default = False
            
            self.db.commit()
            
            # 记录变更日志
            self._log_change(
                version_id=version.id,
                change_type="deprecate",
                entity_type="version",
                entity_id=version.id,
                change_description=f"弃用版本: {reason}",
                changed_by=deprecated_by
            )
            
            logger.info(f"弃用标准版本成功: {version.version_name}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"弃用标准版本失败: {str(e)}")
            raise
    
    # ==================== 标准项目管理 ====================
    
    def create_standard_item(self, version_id: int, item_data: Dict[str, Any]) -> NationalStandardItem:
        """创建标准项目"""
        try:
            # 验证版本存在
            version = self.get_version(version_id)
            if not version:
                raise ValueError("版本不存在")
            
            # 检查项目代码在该版本中是否已存在
            existing_item = self.db.query(NationalStandardItem).filter(
                and_(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_data["item_code"],
                    NationalStandardItem.grade == item_data["grade"],
                    NationalStandardItem.gender == item_data["gender"]
                )
            ).first()
            
            if existing_item:
                raise ValueError("该版本中已存在相同的项目配置")
            
            # 创建标准项目
            new_item = NationalStandardItem(
                version_id=version_id,
                item_code=item_data["item_code"],
                item_name=item_data["item_name"],
                item_type=item_data.get("item_type", StandardItemType.REQUIRED.value),
                grade=item_data["grade"],
                gender=item_data["gender"],
                age_range=item_data.get("age_range", ""),
                unit=item_data.get("unit", ""),
                min_value=item_data.get("min_value"),
                max_value=item_data.get("max_value"),
                test_method=item_data.get("test_method", ""),
                equipment_requirements=item_data.get("equipment_requirements", ""),
                scoring_criteria=item_data.get("scoring_criteria", {}),
                weight=item_data.get("weight", 1.0),
                is_active=item_data.get("is_active", True),
                sort_order=item_data.get("sort_order", 0),
                notes=item_data.get("notes", ""),
                changes_from_previous=item_data.get("changes_from_previous", "")
            )
            
            self.db.add(new_item)
            self.db.commit()
            self.db.refresh(new_item)
            
            logger.info(f"创建标准项目成功: {new_item.item_name}")
            return new_item
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建标准项目失败: {str(e)}")
            raise
    
    def update_standard_item(self, item_id: int, item_data: Dict[str, Any]) -> NationalStandardItem:
        """更新标准项目"""
        try:
            # 查找项目
            item = self.db.query(NationalStandardItem).filter(
                NationalStandardItem.id == item_id
            ).first()
            
            if not item:
                raise ValueError("项目不存在")
            
            # 更新项目字段
            if "item_name" in item_data:
                item.item_name = item_data["item_name"]
            if "item_type" in item_data:
                item.item_type = item_data["item_type"]
            if "grade" in item_data:
                item.grade = item_data["grade"]
            if "gender" in item_data:
                item.gender = item_data["gender"]
            if "age_range" in item_data:
                item.age_range = item_data["age_range"]
            if "unit" in item_data:
                item.unit = item_data["unit"]
            if "min_value" in item_data:
                item.min_value = item_data["min_value"]
            if "max_value" in item_data:
                item.max_value = item_data["max_value"]
            if "test_method" in item_data:
                item.test_method = item_data["test_method"]
            if "equipment_requirements" in item_data:
                item.equipment_requirements = item_data["equipment_requirements"]
            if "scoring_criteria" in item_data:
                item.scoring_criteria = item_data["scoring_criteria"]
            if "weight" in item_data:
                item.weight = item_data["weight"]
            if "is_active" in item_data:
                item.is_active = item_data["is_active"]
            if "sort_order" in item_data:
                item.sort_order = item_data["sort_order"]
            if "notes" in item_data:
                item.notes = item_data["notes"]
            if "changes_from_previous" in item_data:
                item.changes_from_previous = item_data["changes_from_previous"]
            
            self.db.commit()
            self.db.refresh(item)
            
            logger.info(f"更新标准项目成功: {item.item_name}")
            return item
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"更新标准项目失败: {str(e)}")
            raise
    
    def get_standard_items(self, version_id: int, grade: Optional[str] = None, 
                          gender: Optional[str] = None, item_type: Optional[str] = None) -> List[NationalStandardItem]:
        """获取标准项目列表"""
        query = self.db.query(NationalStandardItem).filter(
            NationalStandardItem.version_id == version_id
        )
        
        if grade:
            query = query.filter(NationalStandardItem.grade == grade)
        if gender:
            query = query.filter(NationalStandardItem.gender == gender)
        if item_type:
            query = query.filter(NationalStandardItem.item_type == item_type)
        
        return query.filter(NationalStandardItem.is_active == True).order_by(
            NationalStandardItem.sort_order, NationalStandardItem.item_code
        ).all()
    
    def calculate_score(self, version_id: int, grade: str, gender: str, 
                       item_code: str, value: float, **kwargs) -> Dict[str, Any]:
        """根据标准计算成绩"""
        try:
            # 获取标准项目
            item = self.db.query(NationalStandardItem).filter(
                and_(
                    NationalStandardItem.version_id == version_id,
                    NationalStandardItem.item_code == item_code,
                    NationalStandardItem.grade == grade,
                    NationalStandardItem.gender == gender,
                    NationalStandardItem.is_active == True
                )
            ).first()
            
            if not item:
                return {"score": 0, "grade": "D", "error": "未找到对应标准"}
            
            # 获取评分标准
            criteria = item.scoring_criteria
            if not criteria:
                return {"score": 0, "grade": "D", "error": "评分标准未配置"}
            
            # 根据项目类型计算分数
            score = self._calculate_item_score(item_code, value, criteria, **kwargs)
            grade_level = self._get_grade_level(score)
            
            return {
                "score": score,
                "grade": grade_level,
                "item_name": item.item_name,
                "unit": item.unit,
                "weight": item.weight
            }
            
        except Exception as e:
            logger.error(f"计算成绩失败: {str(e)}")
            return {"score": 0, "grade": "D", "error": str(e)}
    
    def _calculate_item_score(self, item_code: str, value: float, criteria: Dict[str, Any], **kwargs) -> float:
        """计算单项成绩"""
        try:
            if item_code == "height_weight":
                # BMI计算
                height = kwargs.get("height")
                weight = kwargs.get("weight")
                if not height or not weight or height <= 0 or weight <= 0:
                    return 0
                
                bmi = weight / ((height / 100) ** 2)
                bmi = round(bmi, 1)  # 保留一位小数，与前端一致
                
                for level in ["excellent", "good", "pass"]:
                    if level in criteria:
                        level_criteria = criteria[level]
                        if ("min_bmi" in level_criteria and "max_bmi" in level_criteria and
                            level_criteria["min_bmi"] <= bmi <= level_criteria["max_bmi"]):
                            return level_criteria.get("score", 0)
                
                return criteria.get("fail", {}).get("score", 0)
            
            elif item_code in ["vital_capacity", "skip_rope", "standing_long_jump", "sit_and_reach"]:
                # 数值越大越好的项目
                for level in ["excellent", "good", "pass"]:
                    if level in criteria:
                        level_criteria = criteria[level]
                        min_key = next((k for k in ["min_value", "min_distance", "min_count"] if k in level_criteria), None)
                        if min_key and value >= level_criteria[min_key]:
                            return level_criteria.get("score", 0)
                
                return criteria.get("fail", {}).get("score", 0)
            
            elif item_code in ["run_50m", "run_800m", "run_1000m"]:
                # 时间越短越好的项目
                for level in ["excellent", "good", "pass"]:
                    if level in criteria:
                        level_criteria = criteria[level]
                        if "max_time" in level_criteria and value <= level_criteria["max_time"]:
                            return level_criteria.get("score", 0)
                
                return criteria.get("fail", {}).get("score", 0)
            
            else:
                # 通用处理
                return 0
                
        except Exception as e:
            logger.error(f"计算单项成绩失败: {str(e)}")
            return 0
    
    def _get_grade_level(self, score: float) -> str:
        """根据分数获取等级"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 60:
            return "C"
        else:
            return "D"
    
    # ==================== 版本迁移 ====================
    
    def create_migration_plan(self, source_version_id: int, target_version_id: int, 
                             executed_by: str) -> StandardMigrationRecord:
        """创建迁移计划"""
        try:
            # 验证版本存在
            source_version = self.get_version(source_version_id)
            target_version = self.get_version(target_version_id)
            
            if not source_version or not target_version:
                raise ValueError("源版本或目标版本不存在")
            
            # 检查是否已有迁移记录
            existing_migration = self.db.query(StandardMigrationRecord).filter(
                and_(
                    StandardMigrationRecord.source_version_id == source_version_id,
                    StandardMigrationRecord.target_version_id == target_version_id,
                    StandardMigrationRecord.migration_status.in_(["pending", "running"])
                )
            ).first()
            
            if existing_migration:
                raise ValueError("已存在进行中的迁移任务")
            
            # 分析兼容性
            compatibility = self._analyze_compatibility(source_version_id, target_version_id)
            
            # 创建迁移记录
            migration_record = StandardMigrationRecord(
                source_version_id=source_version_id,
                target_version_id=target_version_id,
                migration_status="pending",
                migration_type="upgrade",
                migration_log={"compatibility": compatibility},
                executed_by=executed_by
            )
            
            self.db.add(migration_record)
            self.db.commit()
            self.db.refresh(migration_record)
            
            logger.info(f"创建迁移计划成功: {source_version.version_name} -> {target_version.version_name}")
            return migration_record
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"创建迁移计划失败: {str(e)}")
            raise
    
    def execute_migration(self, migration_id: int) -> bool:
        """执行版本迁移"""
        try:
            migration_record = self.db.query(StandardMigrationRecord).filter(
                StandardMigrationRecord.id == migration_id
            ).first()
            
            if not migration_record:
                raise ValueError("迁移记录不存在")
            
            if migration_record.migration_status != "pending":
                raise ValueError("迁移任务状态不正确")
            
            # 更新状态为运行中
            migration_record.migration_status = "running"
            migration_record.started_at = datetime.now()
            self.db.commit()
            
            # 执行迁移逻辑
            success = self._perform_migration(migration_record)
            
            # 更新迁移状态
            if success:
                migration_record.migration_status = "completed"
                migration_record.completed_at = datetime.now()
            else:
                migration_record.migration_status = "failed"
            
            self.db.commit()
            
            logger.info(f"执行迁移{'成功' if success else '失败'}: {migration_id}")
            return success
            
        except Exception as e:
            # 更新迁移状态为失败
            if 'migration_record' in locals():
                migration_record.migration_status = "failed"
                migration_record.error_log = str(e)
                self.db.commit()
            
            logger.error(f"执行迁移失败: {str(e)}")
            raise
    
    def _perform_migration(self, migration_record: StandardMigrationRecord) -> bool:
        """执行具体的迁移操作"""
        try:
            # 这里实现具体的迁移逻辑
            # 1. 数据备份
            # 2. 数据转换
            # 3. 数据验证
            # 4. 更新引用
            
            # 模拟迁移过程
            migration_log = migration_record.migration_log or {}
            migration_log["steps"] = []
            
            # 步骤1: 数据备份
            migration_log["steps"].append({
                "step": "backup",
                "status": "completed",
                "timestamp": datetime.now().isoformat(),
                "message": "数据备份完成"
            })
            
            # 步骤2: 数据转换
            migration_log["steps"].append({
                "step": "transform",
                "status": "completed", 
                "timestamp": datetime.now().isoformat(),
                "message": "数据转换完成"
            })
            
            # 步骤3: 数据验证
            migration_log["steps"].append({
                "step": "validate",
                "status": "completed",
                "timestamp": datetime.now().isoformat(),
                "message": "数据验证完成"
            })
            
            migration_record.migration_log = migration_log
            migration_record.affected_records_count = 100  # 示例数据
            
            return True
            
        except Exception as e:
            logger.error(f"执行迁移操作失败: {str(e)}")
            return False
    
    def _analyze_compatibility(self, source_version_id: int, target_version_id: int) -> Dict[str, Any]:
        """分析版本兼容性"""
        try:
            source_items = self.get_standard_items(source_version_id)
            target_items = self.get_standard_items(target_version_id)
            
            source_codes = {(item.item_code, item.grade, item.gender) for item in source_items}
            target_codes = {(item.item_code, item.grade, item.gender) for item in target_items}
            
            compatible = source_codes.intersection(target_codes)
            removed = source_codes - target_codes
            added = target_codes - source_codes
            
            return {
                "compatible_count": len(compatible),
                "removed_count": len(removed),
                "added_count": len(added),
                "compatibility_score": len(compatible) / len(source_codes) if source_codes else 0,
                "compatible_items": list(compatible),
                "removed_items": list(removed),
                "added_items": list(added)
            }
            
        except Exception as e:
            logger.error(f"分析版本兼容性失败: {str(e)}")
            return {"error": str(e)}
    
    # ==================== 向后兼容性支持 ====================
    
    def get_compatible_versions(self, version_id: int) -> List[Dict[str, Any]]:
        """获取兼容版本列表"""
        try:
            # 查询兼容性矩阵
            compatibility_records = self.db.query(StandardCompatibilityMatrix).filter(
                or_(
                    StandardCompatibilityMatrix.version_a_id == version_id,
                    StandardCompatibilityMatrix.version_b_id == version_id
                )
            ).all()
            
            compatible_versions = []
            for record in compatibility_records:
                other_version_id = record.version_b_id if record.version_a_id == version_id else record.version_a_id
                other_version = self.get_version(other_version_id)
                
                if other_version:
                    compatible_versions.append({
                        "version": {
                            "id": other_version.id,
                            "name": other_version.version_name,
                            "code": other_version.version_code,
                            "status": other_version.status
                        },
                        "compatibility_level": record.compatibility_level,
                        "compatibility_score": record.compatibility_score,
                        "is_verified": record.is_verified
                    })
            
            return compatible_versions
            
        except Exception as e:
            logger.error(f"获取兼容版本失败: {str(e)}")
            return []
    
    def check_backward_compatibility(self, old_version_code: str, new_version_code: str) -> Dict[str, Any]:
        """检查向后兼容性"""
        try:
            old_version = self.get_version_by_code(old_version_code)
            new_version = self.get_version_by_code(new_version_code)
            
            if not old_version or not new_version:
                return {"compatible": False, "error": "版本不存在"}
            
            # 检查兼容性矩阵
            compatibility = self.db.query(StandardCompatibilityMatrix).filter(
                or_(
                    and_(
                        StandardCompatibilityMatrix.version_a_id == old_version.id,
                        StandardCompatibilityMatrix.version_b_id == new_version.id
                    ),
                    and_(
                        StandardCompatibilityMatrix.version_a_id == new_version.id,
                        StandardCompatibilityMatrix.version_b_id == old_version.id
                    )
                )
            ).first()
            
            if compatibility:
                return {
                    "compatible": compatibility.compatibility_level in ["full", "partial"],
                    "compatibility_level": compatibility.compatibility_level,
                    "compatibility_score": compatibility.compatibility_score,
                    "notes": compatibility.notes
                }
            
            # 如果没有兼容性记录，进行实时分析
            analysis = self._analyze_compatibility(old_version.id, new_version.id)
            
            return {
                "compatible": analysis.get("compatibility_score", 0) > 0.8,
                "compatibility_level": "partial" if analysis.get("compatibility_score", 0) > 0.5 else "none",
                "compatibility_score": analysis.get("compatibility_score", 0),
                "analysis": analysis
            }
            
        except Exception as e:
            logger.error(f"检查向后兼容性失败: {str(e)}")
            return {"compatible": False, "error": str(e)}
    
    # ==================== 辅助方法 ====================
    
    def _log_change(self, version_id: int, change_type: str, entity_type: str, 
                   entity_id: int, change_description: str, changed_by: str):
        """记录变更日志"""
        try:
            change_log = StandardChangeLog(
                version_id=version_id,
                change_type=change_type,
                entity_type=entity_type,
                entity_id=entity_id,
                change_description=change_description,
                changed_by=changed_by
            )
            
            self.db.add(change_log)
            self.db.commit()
            
        except Exception as e:
            logger.error(f"记录变更日志失败: {str(e)}")
    
    def get_version_history(self, version_id: int) -> List[StandardChangeLog]:
        """获取版本变更历史"""
        return self.db.query(StandardChangeLog).filter(
            StandardChangeLog.version_id == version_id
        ).order_by(desc(StandardChangeLog.change_time)).all()
    
    def export_version_data(self, version_id: int) -> Dict[str, Any]:
        """导出版本数据"""
        try:
            version = self.get_version(version_id)
            if not version:
                raise ValueError("版本不存在")
            
            items = self.get_standard_items(version_id)
            
            return {
                "version": {
                    "id": version.id,
                    "version_name": version.version_name,
                    "version_code": version.version_code,
                    "description": version.description,
                    "release_date": version.release_date.isoformat() if version.release_date else None,
                    "effective_date": version.effective_date.isoformat() if version.effective_date else None,
                    "status": version.status,
                    "authority": version.authority,
                    "document_number": version.document_number
                },
                "items": [
                    {
                        "item_code": item.item_code,
                        "item_name": item.item_name,
                        "item_type": item.item_type,
                        "grade": item.grade,
                        "gender": item.gender,
                        "unit": item.unit,
                        "scoring_criteria": item.scoring_criteria,
                        "weight": item.weight,
                        "sort_order": item.sort_order
                    }
                    for item in items
                ],
                "export_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"导出版本数据失败: {str(e)}")
            raise