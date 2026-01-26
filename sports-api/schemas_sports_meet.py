# 体育教学辅助系统 - 运动会系统Pydantic数据模式定义

from pydantic import BaseModel, Field, validator, field_validator, computed_field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

# 枚举类型
class SportsMeetStatusEnum(str, Enum):
    planning = "planning"
    registration = "registration"
    scheduling = "scheduling"
    ongoing = "ongoing"
    finished = "finished"
    cancelled = "cancelled"

class EventTypeEnum(str, Enum):
    individual = "individual"
    team = "team"
    relay = "relay"

class RegistrationStatusEnum(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    cancelled = "cancelled"

class ScheduleStatusEnum(str, Enum):
    scheduled = "scheduled"
    ongoing = "ongoing"
    completed = "completed"
    cancelled = "cancelled"

class ResultStatusEnum(str, Enum):
    provisional = "provisional"
    verified = "verified"
    confirmed = "confirmed"
    disputed = "disputed"
    invalid = "invalid"

# 积分规则预设枚举
class ScoringPresetEnum(str, Enum):
    elementary_6 = "elementary_6"      # 小学6人制
    standard_8 = "standard_8"          # 标准8人制  
    professional_10 = "professional_10" # 专业10人制
    custom = "custom"                   # 自定义

# 团体计分配置Schema
class TeamScoringConfig(BaseModel):
    """团体积分规则配置"""
    enabled: bool = True                                    # 是否启用团体计分
    point_system: ScoringPresetEnum = ScoringPresetEnum.standard_8  # 积分预设
    individual_points: List[float] = Field(
        default=[9.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0],
        description="各名次积分，索引0为第1名"
    )
    relay_multiplier: float = Field(default=1.5, ge=1.0, le=5.0, description="接力项目倍数")
    team_event_multiplier: float = Field(default=2.0, ge=1.0, le=5.0, description="团体项目倍数")
    participation_points: float = Field(default=0.0, ge=0.0, le=5.0, description="参与分")
    
    class Config:
        from_attributes = True

# 积分预设模板常量
SCORING_PRESETS = {
    ScoringPresetEnum.elementary_6: {
        "name": "小学6人制",
        "individual_points": [7.0, 5.0, 4.0, 3.0, 2.0, 1.0],
        "relay_multiplier": 1.5,
        "team_event_multiplier": 2.0,
        "participation_points": 1.0
    },
    ScoringPresetEnum.standard_8: {
        "name": "标准8人制",
        "individual_points": [9.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0],
        "relay_multiplier": 1.5,
        "team_event_multiplier": 2.0,
        "participation_points": 0.0
    },
    ScoringPresetEnum.professional_10: {
        "name": "专业10人制",
        "individual_points": [10.0, 8.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.5, 1.0, 0.5],
        "relay_multiplier": 2.0,
        "team_event_multiplier": 2.0,
        "participation_points": 0.0
    }
}

# 基础模式
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# 运动会相关模式
class SportsMeetBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: date
    end_date: date
    registration_start: datetime
    registration_end: datetime
    venue: Optional[str] = Field(None, max_length=200)
    organizer: Optional[str] = Field(None, max_length=200)
    contact_person: Optional[str] = Field(None, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=20)
    rules: Optional[Dict[str, Any]] = None
    max_events_per_student: int = Field(default=3, ge=1, le=10)
    allow_team_events: bool = True

    @validator('end_date')
    def validate_end_date(cls, v, values):
        if 'start_date' in values and v < values['start_date']:
            raise ValueError('结束日期不能早于开始日期')
        return v

    @validator('registration_end')
    def validate_registration_end(cls, v, values):
        if 'registration_start' in values and v <= values['registration_start']:
            raise ValueError('报名结束时间必须晚于报名开始时间')
        return v

class SportsMeetCreate(SportsMeetBase):
    school_id: Optional[int] = None

class SportsMeetUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    registration_start: Optional[datetime] = None
    registration_end: Optional[datetime] = None
    venue: Optional[str] = Field(None, max_length=200)
    organizer: Optional[str] = Field(None, max_length=200)
    contact_person: Optional[str] = Field(None, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=20)
    rules: Optional[Dict[str, Any]] = None
    max_events_per_student: Optional[int] = Field(None, ge=1, le=10)
    allow_team_events: Optional[bool] = None
    status: Optional[SportsMeetStatusEnum] = None

class SportsMeetResponse(SportsMeetBase):
    id: int
    status: SportsMeetStatusEnum
    total_events: int
    total_registrations: int
    school_id: Optional[int] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

# 场地相关模式
class VenueBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100)
    type: Optional[str] = Field(None, max_length=50)
    capacity: Optional[int] = Field(default=1, ge=1)
    status: Optional[str] = Field(default="可用", max_length=50)

class VenueCreate(VenueBase):
    pass

class VenueUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    type: Optional[str] = Field(None, max_length=50)
    capacity: Optional[int] = Field(None, ge=1)
    status: Optional[str] = Field(None, max_length=50)

class VenueResponse(VenueBase):
    id: int
    sports_meet_id: int
    created_at: datetime
    updated_at: datetime

# 裁判员相关模式
class RefereeBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100)
    gender: Optional[str] = Field(None, max_length=10)
    phone: Optional[str] = Field(None, max_length=20)
    specialty: Optional[str] = Field(None, max_length=50)
    work_type: Optional[str] = Field(None, max_length=50)
    assigned_events: Optional[List[int]] = None
    remarks: Optional[str] = None

class RefereeCreate(RefereeBase):
    sports_meet_id: int

class RefereeUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    gender: Optional[str] = Field(None, max_length=10)
    phone: Optional[str] = Field(None, max_length=20)
    specialty: Optional[str] = Field(None, max_length=50)
    work_type: Optional[str] = Field(None, max_length=50)
    assigned_events: Optional[List[int]] = None
    remarks: Optional[str] = None

class RefereeResponse(RefereeBase):
    id: int
    sports_meet_id: int
    created_at: datetime
    updated_at: datetime

# 比赛项目相关模式
class EventBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    event_type: EventTypeEnum = EventTypeEnum.individual
    gender: Optional[str] = Field(None, max_length=10)
    grade_range: Optional[List[str]] = None
    min_age: Optional[int] = Field(None, ge=6, le=18)
    max_age: Optional[int] = Field(None, ge=6, le=18)
    referee_code: Optional[str] = Field(None, max_length=20)
    max_participants: Optional[int] = Field(None, ge=1)
    max_participants_per_class_male: Optional[int] = Field(None, ge=0)
    max_participants_per_class_female: Optional[int] = Field(None, ge=0)
    # max_participants_per_class_gender: Optional[int] = Field(None, ge=0)
    team_size: Optional[int] = Field(None, ge=2, le=20)
    qualification_rules: Optional[Dict[str, Any]] = None
    scoring_rules: Optional[Dict[str, Any]] = None
    scheduling_rules: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    rules: Optional[str] = None
    equipment_needed: Optional[str] = None

    @validator('max_age')
    def validate_max_age(cls, v, values):
        if v and 'min_age' in values and values['min_age'] and v < values['min_age']:
            raise ValueError('最大年龄不能小于最小年龄')
        return v

class EventCreate(EventBase):
    sports_meet_id: int

class EventUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    event_type: Optional[EventTypeEnum] = None
    gender: Optional[str] = Field(None, max_length=10)
    grade_range: Optional[List[str]] = None
    min_age: Optional[int] = Field(None, ge=6, le=18)
    max_age: Optional[int] = Field(None, ge=6, le=18)
    referee_code: Optional[str] = Field(None, max_length=20)
    max_participants: Optional[int] = Field(None, ge=1)
    max_participants_per_class_male: Optional[int] = Field(None, ge=0)
    max_participants_per_class_female: Optional[int] = Field(None, ge=0)
    # max_participants_per_class_gender: Optional[int] = Field(None, ge=0)
    team_size: Optional[int] = Field(None, ge=2, le=20)
    qualification_rules: Optional[Dict[str, Any]] = None
    scoring_rules: Optional[Dict[str, Any]] = None
    scheduling_rules: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    rules: Optional[str] = None
    equipment_needed: Optional[str] = None
    is_active: Optional[bool] = None

class EventResponse(EventBase):
    id: int
    sports_meet_id: int
    is_active: bool
    registration_count: int
    created_at: datetime
    updated_at: datetime

# 报名相关模式
class RegistrationBase(BaseSchema):
    student_name: Optional[str] = Field(None, max_length=100)  # 可选，批量报名时自动填充
    student_no: Optional[str] = Field(None, max_length=50)
    grade: Optional[str] = Field(None, max_length=20)
    class_name: Optional[str] = Field(None, max_length=100)
    gender: Optional[str] = Field(None, max_length=10)
    athlete_number: Optional[str] = Field(None, max_length=20)
    team_name: Optional[str] = Field(None, max_length=100)
    team_members: Optional[List[Dict[str, Any]]] = None
    team_captain_id: Optional[int] = None
    notes: Optional[str] = None
    emergency_contact: Optional[str] = Field(None, max_length=100)
    emergency_phone: Optional[str] = Field(None, max_length=20)

class RegistrationCreate(RegistrationBase):
    sports_meet_id: int
    event_id: int
    student_id: int

class RegistrationUpdate(BaseSchema):
    athlete_number: Optional[str] = Field(None, max_length=20)
    team_name: Optional[str] = Field(None, max_length=100)
    team_members: Optional[List[Dict[str, Any]]] = None
    team_captain_id: Optional[int] = None
    status: Optional[RegistrationStatusEnum] = None
    review_notes: Optional[str] = None
    notes: Optional[str] = None
    emergency_contact: Optional[str] = Field(None, max_length=100)
    emergency_phone: Optional[str] = Field(None, max_length=20)

class RegistrationResponse(RegistrationBase):
    id: int
    sports_meet_id: int
    event_id: int
    student_id: int
    registration_time: datetime
    status: RegistrationStatusEnum
    reviewed_by: Optional[str] = None
    reviewed_time: Optional[datetime] = None
    review_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

# 赛程相关模式
class ScheduleBase(BaseSchema):
    round_name: Optional[str] = Field(None, max_length=50)
    group_name: Optional[str] = Field(None, max_length=50)
    heat_number: Optional[int] = Field(None, ge=1)
    scheduled_date: date
    scheduled_time: datetime
    estimated_duration: Optional[int] = Field(None, ge=1)
    venue: Optional[str] = Field(None, max_length=200)
    track_field: Optional[str] = Field(None, max_length=50)

    # New fields for explicit grouping
    grade: Optional[str] = Field(None, max_length=20)
    gender: Optional[str] = Field(None, max_length=10)

    participants: Optional[List[int]] = None
    lane_assignments: Optional[List[Dict[str, Any]]] = None
    referee_name: Optional[str] = Field(None, max_length=100)
    assistant_referees: Optional[List[str]] = None
    notes: Optional[str] = None
    weather_conditions: Optional[str] = Field(None, max_length=100)

    @field_validator('participants', 'lane_assignments', 'assistant_referees', mode='before')
    @classmethod
    def parse_json_fields(cls, v):
        if isinstance(v, str):
            try:
                import json
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

class ScheduleCreate(ScheduleBase):
    sports_meet_id: int
    event_id: int

class ScheduleUpdate(BaseSchema):
    round_name: Optional[str] = Field(None, max_length=50)
    group_name: Optional[str] = Field(None, max_length=50)
    heat_number: Optional[int] = Field(None, ge=1)
    scheduled_date: Optional[date] = None
    scheduled_time: Optional[datetime] = None
    estimated_duration: Optional[int] = Field(None, ge=1)
    venue: Optional[str] = Field(None, max_length=200)
    track_field: Optional[str] = Field(None, max_length=50)
    participants: Optional[List[int]] = None
    lane_assignments: Optional[List[Dict[str, Any]]] = None
    referee_name: Optional[str] = Field(None, max_length=100)
    assistant_referees: Optional[List[str]] = None
    status: Optional[ScheduleStatusEnum] = None
    actual_start_time: Optional[datetime] = None
    actual_end_time: Optional[datetime] = None
    notes: Optional[str] = None
    weather_conditions: Optional[str] = Field(None, max_length=100)


class ScheduleResponse(ScheduleBase):
    id: int
    sports_meet_id: int
    event_id: int
    participant_count: int
    status: ScheduleStatusEnum
    actual_start_time: Optional[datetime] = None
    actual_end_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    # 关联对象(不直接序列化，用于计算字段)
    event: Optional[EventResponse] = Field(default=None, exclude=True)

    @computed_field
    def eventName(self) -> Optional[str]:
        return self.event.name if self.event else None

    @computed_field
    def date(self) -> Optional[str]:
        return self.scheduled_date.isoformat() if self.scheduled_date else None

    @computed_field
    def startTime(self) -> Optional[str]:
        return self.scheduled_time.strftime('%H:%M') if self.scheduled_time else None

    @computed_field
    def endTime(self) -> Optional[str]:
        if self.scheduled_time and self.estimated_duration:
            from datetime import timedelta
            end_time = self.scheduled_time + timedelta(minutes=self.estimated_duration)
            return end_time.strftime('%H:%M')
        return None

    @computed_field(alias="裁判")
    def referee(self) -> Optional[str]:
        return self.referee_name



    @computed_field
    def groupCount(self) -> Optional[int]:
        # 组数通常指 heat_number，或者是总组数？这里假设显示 heat_number
        return self.heat_number

# 成绩相关模式
class ResultBase(BaseSchema):
    student_name: str = Field(..., min_length=1, max_length=100)
    athlete_number: Optional[str] = Field(None, max_length=20)
    performance: Optional[str] = Field(None, max_length=50)
    performance_value: Optional[float] = None
    performance_unit: Optional[str] = Field(None, max_length=20)
    rank: Optional[int] = Field(None, ge=1)
    points: Optional[float] = Field(None, ge=0)
    is_record: bool = False
    is_final: bool = True
    is_disqualified: bool = False
    notes: Optional[str] = None
    wind_speed: Optional[float] = None
    reaction_time: Optional[float] = None
    status: Optional[ResultStatusEnum] = ResultStatusEnum.provisional

class ResultCreate(ResultBase):
    sports_meet_id: int
    event_id: int
    schedule_id: Optional[int] = None
    registration_id: Optional[int] = 0  # 可选，裁判工作台场景可能没有报名记录
    student_id: int

class ResultUpdate(BaseSchema):
    performance: Optional[str] = Field(None, max_length=50)
    performance_value: Optional[float] = None
    performance_unit: Optional[str] = Field(None, max_length=20)
    rank: Optional[int] = Field(None, ge=1)
    points: Optional[float] = Field(None, ge=0)
    is_record: Optional[bool] = None
    is_final: Optional[bool] = None
    is_disqualified: Optional[bool] = None
    verified: Optional[bool] = None
    notes: Optional[str] = None
    wind_speed: Optional[float] = None
    reaction_time: Optional[float] = None
    status: Optional[ResultStatusEnum] = None

class ResultResponse(ResultBase):
    id: int
    sports_meet_id: int
    event_id: int
    schedule_id: Optional[int] = None
    registration_id: int
    student_id: int
    recorded_by: Optional[str] = None
    recorded_time: datetime
    verified: bool
    verified_by: Optional[str] = None
    verified_time: Optional[datetime] = None
    status: ResultStatusEnum
    created_at: datetime
    updated_at: datetime
    
    # 班级信息：通过 ORM @property class_name 获取，Pydantic from_attributes=True 可自动读取
    class_name: Optional[str] = None

# 分页响应模式
class PaginatedSportsMeetResponse(BaseSchema):
    items: List[SportsMeetResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedEventResponse(BaseSchema):
    items: List[EventResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedRegistrationResponse(BaseSchema):
    items: List[RegistrationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedScheduleResponse(BaseSchema):
    items: List[ScheduleResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedResultResponse(BaseSchema):
    items: List[ResultResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

# 统计相关模式
class SportsMeetStatistics(BaseSchema):
    total_meets: int
    active_meets: int
    total_events: int
    total_registrations: int
    total_participants: int
    completion_rate: float
    popular_events: List[Dict[str, Any]]
    participation_by_grade: Dict[str, int]
    participation_by_gender: Dict[str, int]

class EventStatistics(BaseSchema):
    event_id: int
    event_name: str
    total_registrations: int
    male_participants: int
    female_participants: int
    grade_distribution: Dict[str, int]
    average_performance: Optional[float] = None
    best_performance: Optional[str] = None
    completion_rate: float

# 批量操作模式
class BatchRegistrationCreate(BaseSchema):
    sports_meet_id: int
    event_id: int
    registrations: List[Dict[str, Any]]

class BatchRegistrationApproval(BaseSchema):
    registration_ids: List[int]
    status: RegistrationStatusEnum
    review_notes: Optional[str] = None

class BatchResultCreate(BaseSchema):
    sports_meet_id: int
    event_id: int
    schedule_id: Optional[int] = None
    results: List[Dict[str, Any]]

# 报表相关模式
class SportsMeetReport(BaseSchema):
    sports_meet_id: int
    sports_meet_name: str
    report_type: str
    generated_at: datetime
    data: Dict[str, Any]
    summary: Dict[str, Any]

class CertificateData(BaseSchema):
    student_name: str
    event_name: str
    performance: str
    rank: int
    sports_meet_name: str
    date: date
    template_type: str = "standard"

class ImportPresetEventsRequest(BaseSchema):
    event_names: Optional[List[str]] = None

class BatchEventDeleteRequest(BaseSchema):
    event_ids: List[int]

# 成功响应模式
class SuccessResponse(BaseSchema):
    message: str
    data: Optional[Dict[str, Any]] = None

# 赛事广播动态相关模式
class BroadcastBase(BaseSchema):
    content: str
    type: str = "announcement"
    priority: int = 1
    targets: List[str] = ["big_screen", "mobile_live"]
    is_active: bool = True
    end_time: Optional[datetime] = None

class BroadcastCreate(BroadcastBase):
    sports_meet_id: int

class BroadcastUpdate(BaseSchema):
    content: Optional[str] = None
    type: Optional[str] = None
    priority: Optional[int] = None
    targets: Optional[List[str]] = None
    is_active: Optional[bool] = None
    end_time: Optional[datetime] = None

class BroadcastResponse(BroadcastBase):
    id: int
    sports_meet_id: int
    created_at: datetime
