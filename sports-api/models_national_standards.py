#!/usr/bin/env python3
"""
国家标准版本管理数据模型
National Standards Version Management Models

实现国家学生体质健康标准的版本控制、更新和迁移功能
"""

from sqlalchemy import Column, Integer, String, Date, Text, Boolean, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from base import Base
import enum
from datetime import datetime
from typing import Dict, Any, Optional, List

class StandardVersionStatus(enum.Enum):
    """标准版本状态枚举"""
    DRAFT = "draft"           # 草稿
    ACTIVE = "active"         # 激活
    DEPRECATED = "deprecated" # 已弃用
    ARCHIVED = "archived"     # 已归档

class StandardItemType(enum.Enum):
    """标准项目类型枚举"""
    REQUIRED = "required"     # 必测项目
    OPTIONAL = "optional"     # 选测项目
    SUPPLEMENTARY = "supplementary"  # 补充项目

class NationalStandardVersion(Base):
    """国家标准版本表"""
    __tablename__ = "national_standard_versions"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    version_name = Column(String(100), unique=True, nullable=False, comment="版本名称")
    version_code = Column(String(50), unique=True, nullable=False, comment="版本代码")
    description = Column(Text, comment="版本描述")
    
    # 版本信息
    release_date = Column(Date, nullable=False, comment="发布日期")
    effective_date = Column(Date, nullable=False, comment="生效日期")
    expiry_date = Column(Date, comment="失效日期")
    
    # 版本状态
    status = Column(String(20), default=StandardVersionStatus.DRAFT.value, comment="版本状态")
    is_default = Column(Boolean, default=False, comment="是否为默认版本")
    
    # 版本兼容性
    parent_version_id = Column(Integer, ForeignKey("national_standard_versions.id"), comment="父版本ID")
    compatibility_notes = Column(Text, comment="兼容性说明")
    migration_notes = Column(Text, comment="迁移说明")
    
    # 标准来源
    authority = Column(String(200), default="教育部", comment="发布机构")
    document_number = Column(String(100), comment="文件编号")
    document_url = Column(String(500), comment="文件链接")
    
    # 元数据
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    parent_version = relationship("NationalStandardVersion", remote_side=[id], back_populates="child_versions")
    child_versions = relationship("NationalStandardVersion", back_populates="parent_version")
    standard_items = relationship("NationalStandardItem", back_populates="version")
    migration_records = relationship("StandardMigrationRecord", foreign_keys="StandardMigrationRecord.target_version_id", back_populates="target_version")

class NationalStandardItem(Base):
    """国家标准项目表"""
    __tablename__ = "national_standard_items"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    version_id = Column(Integer, ForeignKey("national_standard_versions.id"), nullable=False, comment="版本ID")
    
    # 项目基本信息
    item_code = Column(String(50), nullable=False, comment="项目代码")
    item_name = Column(String(100), nullable=False, comment="项目名称")
    item_type = Column(String(20), default=StandardItemType.REQUIRED.value, comment="项目类型")
    
    # 适用范围
    grade = Column(String(50), nullable=False, comment="年级")
    gender = Column(String(10), nullable=False, comment="性别")
    age_range = Column(String(20), comment="年龄范围")
    
    # 测试标准
    unit = Column(String(20), comment="单位")
    min_value = Column(Float, comment="最小值")
    max_value = Column(Float, comment="最大值")
    test_method = Column(Text, comment="测试方法")
    equipment_requirements = Column(Text, comment="器材要求")
    
    # 评分标准 (JSON格式存储)
    scoring_criteria = Column(JSON, comment="评分标准")
    
    # 项目权重和配置
    weight = Column(Float, default=1.0, comment="权重")
    is_active = Column(Boolean, default=True, comment="是否启用")
    sort_order = Column(Integer, default=0, comment="排序")
    
    # 备注信息
    notes = Column(Text, comment="备注")
    changes_from_previous = Column(Text, comment="与上一版本的变化")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    version = relationship("NationalStandardVersion", back_populates="standard_items")

class StandardMigrationRecord(Base):
    """标准迁移记录表"""
    __tablename__ = "standard_migration_records"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 迁移信息
    source_version_id = Column(Integer, ForeignKey("national_standard_versions.id"), comment="源版本ID")
    target_version_id = Column(Integer, ForeignKey("national_standard_versions.id"), nullable=False, comment="目标版本ID")
    
    # 迁移状态
    migration_status = Column(String(20), default="pending", comment="迁移状态")
    migration_type = Column(String(20), default="upgrade", comment="迁移类型")
    
    # 迁移详情
    affected_records_count = Column(Integer, default=0, comment="影响记录数")
    migration_log = Column(JSON, comment="迁移日志")
    error_log = Column(Text, comment="错误日志")
    
    # 迁移时间
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    
    # 执行信息
    executed_by = Column(String(100), comment="执行人")
    rollback_data = Column(JSON, comment="回滚数据")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    source_version = relationship("NationalStandardVersion", foreign_keys=[source_version_id])
    target_version = relationship("NationalStandardVersion", foreign_keys=[target_version_id], back_populates="migration_records")

class StandardCompatibilityMatrix(Base):
    """标准兼容性矩阵表"""
    __tablename__ = "standard_compatibility_matrix"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 版本关系
    version_a_id = Column(Integer, ForeignKey("national_standard_versions.id"), nullable=False, comment="版本A ID")
    version_b_id = Column(Integer, ForeignKey("national_standard_versions.id"), nullable=False, comment="版本B ID")
    
    # 兼容性信息
    compatibility_level = Column(String(20), comment="兼容性级别")  # full, partial, none
    compatibility_score = Column(Float, comment="兼容性评分")
    
    # 兼容性详情
    compatible_items = Column(JSON, comment="兼容项目列表")
    incompatible_items = Column(JSON, comment="不兼容项目列表")
    migration_mapping = Column(JSON, comment="迁移映射关系")
    
    # 验证信息
    is_verified = Column(Boolean, default=False, comment="是否已验证")
    verified_by = Column(String(100), comment="验证人")
    verified_at = Column(DateTime, comment="验证时间")
    
    notes = Column(Text, comment="兼容性说明")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    version_a = relationship("NationalStandardVersion", foreign_keys=[version_a_id])
    version_b = relationship("NationalStandardVersion", foreign_keys=[version_b_id])

class StandardChangeLog(Base):
    """标准变更日志表"""
    __tablename__ = "standard_change_logs"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 变更信息
    version_id = Column(Integer, ForeignKey("national_standard_versions.id"), nullable=False, comment="版本ID")
    change_type = Column(String(20), nullable=False, comment="变更类型")  # create, update, delete, activate, deprecate
    
    # 变更内容
    entity_type = Column(String(50), comment="实体类型")  # version, item, criteria
    entity_id = Column(Integer, comment="实体ID")
    field_name = Column(String(100), comment="字段名称")
    old_value = Column(Text, comment="旧值")
    new_value = Column(Text, comment="新值")
    
    # 变更原因
    change_reason = Column(Text, comment="变更原因")
    change_description = Column(Text, comment="变更描述")
    
    # 执行信息
    changed_by = Column(String(100), comment="变更人")
    change_time = Column(DateTime, server_default=func.now(), comment="变更时间")
    
    # 审核信息
    is_approved = Column(Boolean, default=False, comment="是否已审核")
    approved_by = Column(String(100), comment="审核人")
    approved_at = Column(DateTime, comment="审核时间")
    
    # 关联关系
    version = relationship("NationalStandardVersion")