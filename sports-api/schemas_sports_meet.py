# 体育教学辅助系统 - 运动会系统Pydantic数据模式定义

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

# 枚举类型
class SportsMeetStatusEnum(str, Enum):
    planning = "planning"
    registration = "registration"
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

# 比赛项目相关模式
class EventBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    event_type: EventTypeEnum = EventTypeEnum.individual
    gender: Optional[str] = Field(None, max_length=10)
    grade_range: Optional[List[str]] = None
    min_age: Optional[int] = Field(None, ge=6, le=18)
    max_age: Optional[int] = Field(None, ge=6, le=18)
    max_participants: Optional[int] = Field(None, ge=1)
    team_size: Optional[int] = Field(None, ge=2, le=20)
    qualification_rules: Optional[Dict[str, Any]] = None
    scoring_rules: Optional[Dict[str, Any]] = None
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
    max_participants: Optional[int] = Field(None, ge=1)
    team_size: Optional[int] = Field(None, ge=2, le=20)
    qualification_rules: Optional[Dict[str, Any]] = None
    scoring_rules: Optional[Dict[str, Any]] = None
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
    student_name: str = Field(..., min_length=1, max_length=100)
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
    participants: Optional[List[int]] = None
    referee_name: Optional[str] = Field(None, max_length=100)
    assistant_referees: Optional[List[str]] = None
    notes: Optional[str] = None
    weather_conditions: Optional[str] = Field(None, max_length=100)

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

class ResultCreate(ResultBase):
    sports_meet_id: int
    event_id: int
    schedule_id: Optional[int] = None
    registration_id: int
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
    created_at: datetime
    updated_at: datetime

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

# 成功响应模式
class SuccessResponse(BaseSchema):
    message: str
    data: Optional[Dict[str, Any]] = None