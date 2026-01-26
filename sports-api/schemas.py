# 体育教学辅助系统 - Pydantic数据模式定义

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

# 枚举类型
class GenderEnum(str, Enum):
    male = "male"
    female = "female"

class StatusEnum(str, Enum):
    active = "active"
    inactive = "inactive"
    graduated = "graduated"
    transferred = "transferred"
    suspended = "suspended"

class UserRoleEnum(str, Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"
    parent = "parent"

# 基础模式
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# 用户相关模式
class UserBase(BaseSchema):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    real_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    role: UserRoleEnum = UserRoleEnum.student

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128)
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('密码长度至少6位')
        return v

class UserUpdate(BaseSchema):
    email: Optional[EmailStr] = None
    real_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    role: Optional[UserRoleEnum] = None
    status: Optional[StatusEnum] = None

class UserResponse(UserBase):
    id: int
    status: StatusEnum
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

class UserLogin(BaseSchema):
    username: str
    password: str

class TokenResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_info: UserResponse

# 密码管理相关模式
class ChangePasswordRequest(BaseSchema):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)
    
    @validator('new_password')
    def validate_new_password(cls, v):
        from auth import AuthService
        is_valid, message = AuthService.validate_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v

class ResetPasswordRequest(BaseSchema):
    new_password: str = Field(..., min_length=8, max_length=128)
    
    @validator('new_password')
    def validate_password(cls, v):
        from auth import AuthService
        is_valid, message = AuthService.validate_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v

class PasswordResetResponse(BaseSchema):
    message: str
    temporary_password: Optional[str] = None

class UserStatusToggle(BaseSchema):
    status: StatusEnum

# 学生相关模式
class StudentBase(BaseSchema):
    student_no: str = Field(..., min_length=1, max_length=50)
    real_name: str = Field(..., min_length=1, max_length=100)
    gender: GenderEnum
    birth_date: date
    ethnicity: Optional[str] = Field(None, max_length=50)  # 民族字段
    id_card: Optional[str] = Field(None, max_length=18)
    education_id: Optional[str] = Field(None, max_length=50)  # 教育ID字段
    home_address: Optional[str] = None  # 家庭住址字段
    health_status: Optional[str] = None
    allergy_info: Optional[str] = None
    special_notes: Optional[str] = None

class StudentCreate(StudentBase):
    birth_date: Optional[date] = None  # 重写为可选字段，支持智能导入
    enrollment_date: date = Field(default_factory=date.today)
    education_id: Optional[str] = Field(None, max_length=50)  # 重写为可选字段

class StudentUpdate(BaseSchema):
    real_name: Optional[str] = Field(None, min_length=1, max_length=100)
    gender: Optional[GenderEnum] = None
    birth_date: Optional[date] = None
    ethnicity: Optional[str] = Field(None, max_length=50)  # 民族字段
    id_card: Optional[str] = Field(None, max_length=18)
    education_id: Optional[str] = Field(None, max_length=50)  # 教育ID字段
    home_address: Optional[str] = None  # 家庭住址字段
    health_status: Optional[str] = None
    allergy_info: Optional[str] = None
    special_notes: Optional[str] = None
    status: Optional[StatusEnum] = None

class StudentResponse(StudentBase):
    id: int
    status: StatusEnum
    enrollment_date: date
    graduation_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

# 班级相关模式
class ClassBase(BaseSchema):
    class_name: str = Field(..., min_length=1, max_length=100)
    class_code: Optional[str] = Field(None, min_length=5, max_length=5, pattern=r'^\d{5}$')
    grade: str = Field(..., min_length=1, max_length=20)
    grade_code: str = Field(..., min_length=2, max_length=2, pattern=r'^\d{2}$')
    academic_year: str = Field(..., min_length=1, max_length=20)
    class_teacher_name: Optional[str] = Field(None, max_length=100)
    assistant_teacher_name: Optional[str] = Field(None, max_length=100)
    sports_teacher_name: Optional[str] = Field(None, max_length=100)
    classroom: Optional[str] = Field(None, max_length=100)
    max_student_count: int = Field(default=60, ge=1, le=100)

class ClassCreate(ClassBase):
    start_date: date = Field(default_factory=date.today)

class ClassUpdate(BaseSchema):
    class_name: Optional[str] = Field(None, min_length=1, max_length=100)
    class_code: Optional[str] = Field(None, min_length=5, max_length=5, pattern=r'^\d{5}$')
    grade: Optional[str] = Field(None, min_length=1, max_length=20)
    grade_code: Optional[str] = Field(None, min_length=2, max_length=2, pattern=r'^\d{2}$')
    class_teacher_name: Optional[str] = Field(None, max_length=100)
    assistant_teacher_name: Optional[str] = Field(None, max_length=100)
    sports_teacher_name: Optional[str] = Field(None, max_length=100)
    classroom: Optional[str] = Field(None, max_length=100)
    max_student_count: Optional[int] = Field(None, ge=1, le=100)
    status: Optional[StatusEnum] = None

class ClassResponse(ClassBase):
    id: int
    current_student_count: int
    status: StatusEnum
    start_date: date
    end_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

# 体测相关模式
class PhysicalTestBase(BaseSchema):
    student_id: int
    class_id: Optional[int] = None
    test_date: date
    test_type: Optional[str] = Field(None, max_length=50)
    height: Optional[float] = Field(None, ge=0, le=300)
    weight: Optional[float] = Field(None, ge=0, le=200)
    vital_capacity: Optional[int] = Field(None, ge=0, le=10000)
    run_50m: Optional[float] = Field(None, ge=0, le=60)
    run_800m: Optional[int] = Field(None, ge=0, le=3600)
    run_1000m: Optional[int] = Field(None, ge=0, le=3600)
    sit_and_reach: Optional[float] = Field(None, ge=-50, le=100)
    standing_long_jump: Optional[int] = Field(None, ge=0, le=500)
    pull_up: Optional[int] = Field(None, ge=0, le=100)
    skip_rope: Optional[int] = Field(None, ge=0, le=1000)
    sit_up: Optional[int] = Field(None, ge=0, le=1000)
    run_50m_8x: Optional[float] = Field(None, ge=0, le=600)

class PhysicalTestCreate(PhysicalTestBase):
    pass

class PhysicalTestUpdate(BaseSchema):
    test_date: Optional[date] = None
    test_type: Optional[str] = Field(None, max_length=50)
    height: Optional[float] = Field(None, ge=0, le=300)
    weight: Optional[float] = Field(None, ge=0, le=200)
    vital_capacity: Optional[int] = Field(None, ge=0, le=10000)
    run_50m: Optional[float] = Field(None, ge=0, le=60)
    run_800m: Optional[int] = Field(None, ge=0, le=3600)
    run_1000m: Optional[int] = Field(None, ge=0, le=3600)
    sit_and_reach: Optional[float] = Field(None, ge=-50, le=100)
    standing_long_jump: Optional[int] = Field(None, ge=0, le=500)
    pull_up: Optional[int] = Field(None, ge=0, le=100)
    skip_rope: Optional[int] = Field(None, ge=0, le=1000)
    is_approved: Optional[bool] = None
    approved_by: Optional[str] = None
    approved_time: Optional[datetime] = None

class PhysicalTestResponse(PhysicalTestBase):
    id: int
    total_score: Optional[float] = None
    bonus_score: Optional[float] = None  # 加分
    composite_score: Optional[float] = None  # 综合分
    item_scores: Optional[Dict[str, Any]] = None  # 各项单项得分
    grade: Optional[str] = None
    tester_name: Optional[str] = None
    test_notes: Optional[str] = None
    is_official: bool = True
    is_approved: bool = False
    approved_by: Optional[str] = None
    approved_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

# 统计相关模式
class StatisticsSummary(BaseSchema):
    total_students: int
    tested_students: int
    exempt_students: int
    average_score: float
    excellent_rate: float
    good_rate: float
    pass_rate: float
    fail_rate: float

class GradeDistribution(BaseSchema):
    grade: str
    count: int

class ScoreDistribution(BaseSchema):
    range: str
    count: int

class GradeComparison(BaseSchema):
    grade: str
    score: float

class GenderComparison(BaseSchema):
    gender: str
    score: float

class ItemAnalysis(BaseSchema):
    item: str
    score: float

class ItemCompletion(BaseSchema):
    item: str
    count: int
    total: int
    percent: float

class ClassProgress(BaseSchema):
    class_id: int
    class_name: str
    grade: str
    total_students: int
    tested_students: int
    percent: float

class GradeProgress(BaseSchema):
    grade: str
    total_students: int
    tested_students: int
    percent: float

class PhysicalTestStatistics(BaseSchema):
    summary: StatisticsSummary
    grade_distribution: List[GradeDistribution]
    score_distribution: List[ScoreDistribution]
    grade_comparison: List[GradeComparison]
    gender_comparison: List[GenderComparison]
    item_analysis: List[ItemAnalysis]
    item_completion: List[ItemCompletion]
    class_progress: List[ClassProgress]
    grade_progress: Optional[List[GradeProgress]] = None

# 分页响应模式
class PaginatedResponse(BaseSchema):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedStudentResponse(BaseSchema):
    items: List[StudentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedUserResponse(BaseSchema):
    items: List[UserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedClassResponse(BaseSchema):
    items: List[ClassResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class PaginatedPhysicalTestResponse(BaseSchema):
    items: List[PhysicalTestResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

# 错误响应模式
class ErrorResponse(BaseSchema):
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# 成功响应模式
class SuccessResponse(BaseSchema):
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.now)

# 基础响应模式（别名）
BaseResponse = SuccessResponse

# 学生相关响应模式
class StudentListResponse(PaginatedStudentResponse):
    """学生列表响应"""
    pass

class StudentDetailResponse(StudentResponse):
    """学生详细信息响应"""
    class_relations: Optional[List[Any]] = None

# 查询参数模式
class StudentQueryParams(BaseSchema):
    """学生查询参数"""
    page: int = 1
    page_size: int = 10
    search: Optional[str] = None
    class_id: Optional[int] = None
    grade: Optional[str] = None
    gender: Optional[str] = None
    status: Optional[str] = None
    sports_level: Optional[str] = None
# 导入运动会系统模式
from schemas_sports_meet import (
    SportsMeetBase, SportsMeetCreate, SportsMeetUpdate, SportsMeetResponse,
    EventBase, EventCreate, EventUpdate, EventResponse,
    RegistrationBase, RegistrationCreate, RegistrationUpdate, RegistrationResponse,
    ScheduleBase, ScheduleCreate, ScheduleUpdate, ScheduleResponse,
    ResultBase, ResultCreate, ResultUpdate, ResultResponse,
    PaginatedSportsMeetResponse, PaginatedEventResponse, PaginatedRegistrationResponse,
    PaginatedScheduleResponse, PaginatedResultResponse,
    SportsMeetStatistics, EventStatistics, SportsMeetReport, CertificateData,
    BatchRegistrationCreate, BatchRegistrationApproval, BatchResultCreate,
    SportsMeetStatusEnum, EventTypeEnum, RegistrationStatusEnum, ScheduleStatusEnum, ResultStatusEnum
)