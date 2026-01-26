# 体育教学辅助网站 - 运动会系统数据模型定义

from sqlalchemy import Column, Integer, String, Date, Text, Boolean, DateTime, Enum, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from base import Base
import enum
from datetime import datetime

# 运动会状态枚举
class SportsMeetStatusEnum(enum.Enum):
    """运动会状态枚举"""
    planning = "planning"        # 筹备中
    registration = "registration"  # 报名中
    scheduling = "scheduling"    # 编排中
    ongoing = "ongoing"         # 进行中
    finished = "finished"       # 已结束
    cancelled = "cancelled"     # 已取消

# 比赛项目类型枚举
class EventTypeEnum(enum.Enum):
    """比赛项目类型枚举"""
    individual = "individual"   # 个人项目
    team = "team"              # 团体项目
    relay = "relay"            # 接力项目

# 报名状态枚举
class RegistrationStatusEnum(enum.Enum):
    """报名状态枚举"""
    pending = "pending"        # 待审核
    approved = "approved"      # 已通过
    rejected = "rejected"      # 已拒绝
    cancelled = "cancelled"    # 已取消

# 赛程状态枚举
class ScheduleStatusEnum(enum.Enum):
    """赛程状态枚举"""
    scheduled = "scheduled"    # 已安排
    ongoing = "ongoing"        # 进行中
    completed = "completed"    # 已完成
    cancelled = "cancelled"    # 已取消

# 成绩状态枚举
class ResultStatusEnum(enum.Enum):
    """成绩状态枚举"""
    provisional = "provisional"  # 临时成绩 (初录)
    verified = "verified"        # 已核实 (裁判确认)
    confirmed = "confirmed"      # 已确认 (总裁判长签字/最终发布)
    disputed = "disputed"        # 争议中 (提起申诉)
    invalid = "invalid"          # 无效成绩


# 运动会模型
class SportsMeet(Base):
    """运动会信息表"""
    __tablename__ = "sports_meets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, comment="运动会名称")
    description = Column(Text, comment="运动会描述")
    
    # 时间安排
    start_date = Column(Date, nullable=False, comment="开始日期")
    end_date = Column(Date, nullable=False, comment="结束日期")
    registration_start = Column(DateTime, nullable=False, comment="报名开始时间")
    registration_end = Column(DateTime, nullable=False, comment="报名结束时间")
    
    # 基本信息
    venue = Column(String(200), comment="比赛场地")
    organizer = Column(String(200), comment="主办方")
    contact_person = Column(String(100), comment="联系人")
    contact_phone = Column(String(20), comment="联系电话")
    
    # 规则配置
    rules = Column(JSON, comment="比赛规则配置")
    max_events_per_student = Column(Integer, default=3, comment="每人最多报名项目数")
    allow_team_events = Column(Boolean, default=True, comment="是否允许团体项目")
    
    # 状态信息
    status = Column(Enum(SportsMeetStatusEnum), default=SportsMeetStatusEnum.planning, comment="运动会状态")
    total_events = Column(Integer, default=0, comment="比赛项目总数")
    total_registrations = Column(Integer, default=0, comment="报名总数")
    
    # 学校关联
    school_id = Column(Integer, ForeignKey("schools.id"), comment="所属学校ID")
    
    # 创建信息
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    events = relationship("Event", back_populates="sports_meet", cascade="all, delete-orphan")
    registrations = relationship("Registration", back_populates="sports_meet", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="sports_meet", cascade="all, delete-orphan")
    venues = relationship("Venue", back_populates="sports_meet", cascade="all, delete-orphan")
    referees = relationship("Referee", back_populates="sports_meet", cascade="all, delete-orphan")


# 裁判员模型
class Referee(Base):
    """裁判员信息表"""
    __tablename__ = "referees"

    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    
    name = Column(String(100), nullable=False, comment="姓名")
    gender = Column(String(10), comment="性别")
    phone = Column(String(20), comment="联系电话")
    specialty = Column(String(50), comment="专业特长")
    work_type = Column(String(50), comment="工作类型")
    
    # 分配的项目 (存储项目ID列表)
    assigned_events = Column(JSON, comment="分配的项目ID列表")
    remarks = Column(Text, comment="备注/分工详细说明")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet", back_populates="referees")

# 比赛项目模型
class Event(Base):
    """比赛项目表"""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    
    # 项目基本信息
    name = Column(String(100), nullable=False, comment="项目名称")
    category = Column(String(50), comment="项目分类")
    event_type = Column(Enum(EventTypeEnum), default=EventTypeEnum.individual, comment="项目类型")
    
    # 参赛条件
    gender = Column(String(10), comment="性别要求 (male/female/mixed)")
    grade_range = Column(JSON, comment="年级范围")
    min_age = Column(Integer, comment="最小年龄")
    max_age = Column(Integer, comment="最大年龄")
    
    # 项目设置
    referee_code = Column(String(20), comment="免登录录入口令")
    max_participants = Column(Integer, comment="最大参赛人数")
    team_size = Column(Integer, comment="团队人数(团体项目)")
    # max_participants_per_class_gender = Column(Integer, comment="每班每性别最大报名人数") # Deprecated
    max_participants_per_class_male = Column(Integer, comment="每班男生最大报名人数")
    max_participants_per_class_female = Column(Integer, comment="每班女生最大报名人数")
    qualification_rules = Column(JSON, comment="参赛资格规则")
    scoring_rules = Column(JSON, comment="计分规则")
    scheduling_rules = Column(JSON, comment="编排规则")
    
    # 项目描述
    description = Column(Text, comment="项目描述")
    rules = Column(Text, comment="比赛规则")
    equipment_needed = Column(Text, comment="所需器材")
    
    # 状态信息
    is_active = Column(Boolean, default=True, comment="是否启用")
    registration_count = Column(Integer, default=0, comment="报名人数")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet", back_populates="events")
    registrations = relationship("Registration", back_populates="event", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="event", cascade="all, delete-orphan")
    results = relationship("Result", back_populates="event", cascade="all, delete-orphan")

# 报名记录模型
class Registration(Base):
    """报名记录表"""
    __tablename__ = "registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, comment="项目ID")
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, comment="学生ID")
    
    # 学生信息快照
    student_name = Column(String(100), nullable=False, comment="学生姓名")
    student_no = Column(String(50), comment="学籍号")
    grade = Column(String(20), comment="年级")
    class_name = Column(String(100), comment="班级")
    gender = Column(String(10), comment="性别")
    
    # 报名信息
    athlete_number = Column(String(20), comment="运动员号码")
    registration_time = Column(DateTime, server_default=func.now(), comment="报名时间")
    
    # 团队信息（团体项目）
    team_name = Column(String(100), comment="队伍名称")
    team_members = Column(JSON, comment="队员信息")
    team_captain_id = Column(Integer, comment="队长ID")
    
    # 审核信息
    status = Column(Enum(RegistrationStatusEnum), default=RegistrationStatusEnum.pending, comment="报名状态")
    reviewed_by = Column(String(100), comment="审核人")
    reviewed_time = Column(DateTime, comment="审核时间")
    review_notes = Column(Text, comment="审核备注")
    
    # 其他信息
    notes = Column(Text, comment="报名备注")
    emergency_contact = Column(String(100), comment="紧急联系人")
    emergency_phone = Column(String(20), comment="紧急联系电话")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")
    student = relationship("Student")
    results = relationship("Result", back_populates="registration", cascade="all, delete-orphan")

# 赛程安排模型
class Schedule(Base):
    """赛程安排表"""
    __tablename__ = "schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, comment="项目ID")
    
    # 赛程信息
    round_name = Column(String(50), comment="轮次名称 (预赛/半决赛/决赛)")
    group_name = Column(String(50), comment="分组名称")
    heat_number = Column(Integer, comment="组次号")
    
    # 时间安排
    scheduled_date = Column(Date, nullable=False, comment="比赛日期")
    scheduled_time = Column(DateTime, nullable=False, comment="比赛时间")
    estimated_duration = Column(Integer, comment="预计时长(分钟)")
    
    # 场地信息
    venue = Column(String(200), comment="比赛场地")
    track_field = Column(String(50), comment="跑道/场地号")

    # 分组信息 - Explicitly store grouping metadata
    grade = Column(String(20), comment="年级")
    gender = Column(String(10), comment="性别")
    
    # 参赛者信息
    participants = Column(JSON, comment="参赛者ID列表")
    lane_assignments = Column(JSON, comment="道次/分组详细信息")
    participant_count = Column(Integer, default=0, comment="参赛人数")
    
    # 裁判信息
    referee_name = Column(String(100), comment="主裁判")
    assistant_referees = Column(JSON, comment="副裁判列表")
    
    # 状态信息
    status = Column(Enum(ScheduleStatusEnum), default=ScheduleStatusEnum.scheduled, comment="赛程状态")
    actual_start_time = Column(DateTime, comment="实际开始时间")
    actual_end_time = Column(DateTime, comment="实际结束时间")
    
    # 备注信息
    notes = Column(Text, comment="赛程备注")
    weather_conditions = Column(String(100), comment="天气条件")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet", back_populates="schedules")
    event = relationship("Event", back_populates="schedules")
    results = relationship("Result", back_populates="schedule", cascade="all, delete-orphan")

# 比赛成绩模型
class Result(Base):
    """比赛成绩表"""
    __tablename__ = "results"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, comment="项目ID")
    schedule_id = Column(Integer, ForeignKey("schedules.id"), comment="赛程ID")
    registration_id = Column(Integer, ForeignKey("registrations.id"), nullable=False, comment="报名ID")
    
    # 学生信息快照
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, comment="学生ID")
    student_name = Column(String(100), nullable=False, comment="学生姓名")
    athlete_number = Column(String(20), comment="运动员号码")
    
    # 成绩信息
    performance = Column(String(50), comment="成绩 (时间/距离/分数)")
    performance_value = Column(Float, comment="成绩数值")
    performance_unit = Column(String(20), comment="成绩单位")
    
    # 排名信息
    rank = Column(Integer, comment="排名")
    points = Column(Float, comment="得分")
    
    # 成绩状态
    is_record = Column(Boolean, default=False, comment="是否破纪录")
    is_final = Column(Boolean, default=True, comment="是否最终成绩")
    is_disqualified = Column(Boolean, default=False, comment="是否被取消资格")
    
    # 状态流转
    status = Column(Enum(ResultStatusEnum), default=ResultStatusEnum.provisional, comment="成绩状态")

    # 记录信息
    recorded_by = Column(String(100), comment="记录人")
    recorded_time = Column(DateTime, server_default=func.now(), comment="记录时间")
    verified = Column(Boolean, default=False, comment="是否已验证") # Deprecated, use status
    verified_by = Column(String(100), comment="验证人")
    verified_time = Column(DateTime, comment="验证时间")
    
    # 备注信息
    notes = Column(Text, comment="成绩备注")
    wind_speed = Column(Float, comment="风速(田径项目)")
    reaction_time = Column(Float, comment="反应时间")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet")
    event = relationship("Event", back_populates="results")
    schedule = relationship("Schedule", back_populates="results")
    registration = relationship("Registration", back_populates="results")
    student = relationship("Student")

    @property
    def class_name(self):
        return self.registration.class_name if self.registration else None

# 运动会记录模型
class SportsMeetRecord(Base):
    """运动会记录表"""
    __tablename__ = "sports_meet_records"
    
    id = Column(Integer, primary_key=True, index=True)
    event_name = Column(String(100), nullable=False, comment="项目名称")
    category = Column(String(50), comment="项目分类")
    gender = Column(String(10), comment="性别")
    grade = Column(String(20), comment="年级")
    
    # 记录信息
    record_value = Column(Float, nullable=False, comment="记录数值")
    record_unit = Column(String(20), comment="记录单位")
    record_performance = Column(String(50), comment="记录成绩")
    
    # 创造者信息
    holder_name = Column(String(100), nullable=False, comment="记录保持者")
    holder_class = Column(String(100), comment="所在班级")
    holder_grade = Column(String(20), comment="所在年级")
    
    # 创造时间
    created_date = Column(Date, nullable=False, comment="创造日期")
    sports_meet_name = Column(String(200), comment="运动会名称")
    
    # 记录状态
    is_current = Column(Boolean, default=True, comment="是否为当前记录")
    previous_record = Column(Float, comment="前记录")
    improvement = Column(Float, comment="提升幅度")
    
    # 验证信息
    verified = Column(Boolean, default=False, comment="是否已验证")
    verified_by = Column(String(100), comment="验证人")
    verified_time = Column(DateTime, comment="验证时间")
    
    notes = Column(Text, comment="备注")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

# 场地模型
class Venue(Base):
    """比赛场地表"""
    __tablename__ = "venues"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    
    name = Column(String(100), nullable=False, comment="场地名称")
    type = Column(String(50), comment="场地类型(track/field/court/other)")
    capacity = Column(Integer, default=1, comment="容量(跑道数/同时比赛组数)")
    status = Column(String(50), default="可用", comment="场地状态")
    
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    sports_meet = relationship("SportsMeet", back_populates="venues")

# 赛事广播动态模型
class Broadcast(Base):
    """赛事广播/公告表 - 支持大屏、直播间实时同步"""
    __tablename__ = "broadcasts"
    
    id = Column(Integer, primary_key=True, index=True)
    sports_meet_id = Column(Integer, ForeignKey("sports_meets.id"), nullable=False, comment="运动会ID")
    
    content = Column(Text, nullable=False, comment="广播内容")
    type = Column(String(50), default="announcement", comment="动态类型(announcement/activity/emergency)")
    priority = Column(Integer, default=1, comment="优先级")
    
    # 投放终端 (JSON array, e.g. ["big_screen", "mobile_live"])
    targets = Column(JSON, comment="投放终端")
    
    is_active = Column(Boolean, default=True, comment="是否激活(正在滚动显示)")
    start_time = Column(DateTime, server_default=func.now(), comment="开始时间")
    end_time = Column(DateTime, comment="过期时间")
    
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 关联关系
    sports_meet = relationship("SportsMeet", backref="broadcasts")
