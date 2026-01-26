from sqlalchemy import Column, Integer, String, Date, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from base import Base

class ClassMatch(Base):
    """班级赛信息表 - 独立于运动会系统"""
    __tablename__ = "class_matches"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="比赛主题(如: 三月五年级拔河赛)")
    grade = Column(String(50), nullable=False, comment="适用年级")
    match_date = Column(Date, nullable=False, comment="比赛日期")
    start_time = Column(String(20), comment="开始时间(HH:MM)")
    venue = Column(String(100), comment="比赛场地")
    participants = Column(JSON, comment="参赛班级列表 ['1班', '2班']")
    description = Column(Text, comment="比赛说明/规则")
    status = Column(String(20), default="scheduled", comment="状态: scheduled, ongoing, completed, cancelled")
    
    # 记录管理
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ClassMatchNotice(Base):
    """班级赛通知表 - 走马灯通知"""
    __tablename__ = "class_match_notices"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(String(500), nullable=False, comment="通知内容")
    priority = Column(Integer, default=0, comment="优先级(越高越靠前)")
    is_active = Column(Integer, default=1, comment="是否启用: 1启用 0禁用")
    expires_at = Column(DateTime, nullable=True, comment="过期时间(可选)")
    
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
