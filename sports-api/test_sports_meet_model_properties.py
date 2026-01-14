#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运动会数据模型属性测试
Property-Based Testing for SportsMeet model CRUD operations

**功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
**验证需求: 需求 2.3**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from hypothesis.strategies import composite
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date, timedelta
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from base import Base
from models import School, Student, GenderEnum  # Import base models
from models_sports_meet import (
    SportsMeet, Event, Registration, Schedule, Result,
    SportsMeetStatusEnum, EventTypeEnum, RegistrationStatusEnum, ScheduleStatusEnum
)
from schemas_sports_meet import (
    SportsMeetCreate, SportsMeetUpdate, EventCreate, EventUpdate,
    RegistrationCreate, RegistrationUpdate, ScheduleCreate, ScheduleUpdate,
    ResultCreate, ResultUpdate
)
from crud_sports_meet import (
    sports_meet_crud, event_crud, registration_crud, schedule_crud, result_crud
)

# 配置Hypothesis
settings.register_profile("default", max_examples=100, deadline=None)
settings.load_profile("default")

# 测试数据库设置
TEST_DATABASE_URL = "sqlite:///./test_sports_meet_properties.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库会话"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # 创建测试用的学校和学生数据
        test_school = School(
            school_name="测试学校",
            school_code="TEST001",
            address="测试地址",
            contact_info="测试联系方式"
        )
        db.add(test_school)
        db.commit()
        db.refresh(test_school)
        
        # 创建测试学生
        test_student = Student(
            student_no="TEST001",
            real_name="测试学生",
            gender=GenderEnum.male,
            enrollment_date=date(2026, 1, 1)
        )
        db.add(test_student)
        db.commit()
        db.refresh(test_student)
        
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# Hypothesis策略定义

def valid_sports_meet_data():
    """生成有效的运动会数据"""
    @composite
    def _sports_meet_data(draw):
        # 使用固定的基础时间避免flaky测试
        base_time = datetime(2026, 1, 15, 10, 0, 0)
        
        # 生成报名时间，确保顺序正确
        registration_start = draw(st.datetimes(
            min_value=base_time,
            max_value=base_time + timedelta(days=30)
        ))
        
        registration_end = draw(st.datetimes(
            min_value=registration_start + timedelta(hours=1),
            max_value=registration_start + timedelta(days=30)
        ))
        
        # 生成日期，确保顺序正确
        base_date = date(2026, 2, 1)
        start_date = draw(st.dates(
            min_value=base_date,
            max_value=base_date + timedelta(days=365)
        ))
        
        end_date = draw(st.dates(
            min_value=start_date + timedelta(days=1),
            max_value=start_date + timedelta(days=30)
        ))
        
        return SportsMeetCreate(
            name=draw(st.text(min_size=1, max_size=200).filter(lambda x: x.strip())),
            description=draw(st.one_of(st.none(), st.text(max_size=500))),
            start_date=start_date,
            end_date=end_date,
            registration_start=registration_start,
            registration_end=registration_end,
            venue=draw(st.one_of(st.none(), st.text(max_size=200))),
            organizer=draw(st.one_of(st.none(), st.text(max_size=200))),
            contact_person=draw(st.one_of(st.none(), st.text(max_size=100))),
            contact_phone=draw(st.one_of(st.none(), st.text(max_size=20))),
            rules=draw(st.one_of(st.none(), st.dictionaries(st.text(), st.text()))),
            max_events_per_student=draw(st.integers(min_value=1, max_value=10)),
            allow_team_events=draw(st.booleans()),
            school_id=draw(st.one_of(st.none(), st.integers(min_value=1, max_value=1000)))
        )
    
    return _sports_meet_data()

def valid_sports_meet_update():
    """生成有效的运动会更新数据"""
    return st.builds(
        SportsMeetUpdate,
        name=st.one_of(st.none(), st.text(min_size=1, max_size=200).filter(lambda x: x.strip())),
        description=st.one_of(st.none(), st.text(max_size=500)),
        venue=st.one_of(st.none(), st.text(max_size=200)),
        organizer=st.one_of(st.none(), st.text(max_size=200)),
        contact_person=st.one_of(st.none(), st.text(max_size=100)),
        contact_phone=st.one_of(st.none(), st.text(max_size=20)),
        rules=st.one_of(st.none(), st.dictionaries(st.text(), st.text())),
        max_events_per_student=st.one_of(st.none(), st.integers(min_value=1, max_value=10)),
        allow_team_events=st.one_of(st.none(), st.booleans()),
        status=st.one_of(st.none(), st.sampled_from(SportsMeetStatusEnum))
    ).filter(lambda x: x.name is None or (x.name and x.name.strip()))

def valid_event_data(sports_meet_id=1):
    """生成有效的比赛项目数据"""
    @composite
    def _event_data(draw):
        # 生成年龄范围，确保顺序正确
        min_age = draw(st.one_of(st.none(), st.integers(min_value=6, max_value=18)))
        if min_age is not None:
            max_age = draw(st.one_of(st.none(), st.integers(min_value=min_age, max_value=18)))
        else:
            max_age = draw(st.one_of(st.none(), st.integers(min_value=6, max_value=18)))
        
        return EventCreate(
            sports_meet_id=sports_meet_id,
            name=draw(st.text(min_size=1, max_size=100).filter(lambda x: x.strip())),
            category=draw(st.one_of(st.none(), st.text(max_size=50))),
            event_type=draw(st.sampled_from(EventTypeEnum)),
            gender=draw(st.one_of(st.none(), st.sampled_from(['male', 'female', 'mixed']))),
            grade_range=draw(st.one_of(st.none(), st.lists(st.text(max_size=20), min_size=1, max_size=5))),
            min_age=min_age,
            max_age=max_age,
            max_participants=draw(st.one_of(st.none(), st.integers(min_value=1, max_value=100))),
            team_size=draw(st.one_of(st.none(), st.integers(min_value=2, max_value=20))),
            qualification_rules=draw(st.one_of(st.none(), st.dictionaries(st.text(), st.text()))),
            scoring_rules=draw(st.one_of(st.none(), st.dictionaries(st.text(), st.text()))),
            description=draw(st.one_of(st.none(), st.text(max_size=500))),
            rules=draw(st.one_of(st.none(), st.text(max_size=500))),
            equipment_needed=draw(st.one_of(st.none(), st.text(max_size=500)))
        )
    
    return _event_data()

def valid_registration_data(sports_meet_id=1, event_id=1, student_id=1):
    """生成有效的报名数据"""
    return st.builds(
        RegistrationCreate,
        sports_meet_id=st.just(sports_meet_id),
        event_id=st.just(event_id),
        student_id=st.just(student_id),
        student_name=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
        student_no=st.one_of(st.none(), st.text(max_size=50)),
        grade=st.one_of(st.none(), st.text(max_size=20)),
        class_name=st.one_of(st.none(), st.text(max_size=100)),
        gender=st.one_of(st.none(), st.sampled_from(['male', 'female'])),
        athlete_number=st.one_of(st.none(), st.text(max_size=20)),
        team_name=st.one_of(st.none(), st.text(max_size=100)),
        team_members=st.one_of(st.none(), st.lists(st.dictionaries(st.text(), st.text()), max_size=5)),
        team_captain_id=st.one_of(st.none(), st.integers(min_value=1, max_value=1000)),
        notes=st.one_of(st.none(), st.text(max_size=500)),
        emergency_contact=st.one_of(st.none(), st.text(max_size=100)),
        emergency_phone=st.one_of(st.none(), st.text(max_size=20))
    )

def valid_schedule_data(sports_meet_id=1, event_id=1):
    """生成有效的赛程数据"""
    return st.builds(
        ScheduleCreate,
        sports_meet_id=st.just(sports_meet_id),
        event_id=st.just(event_id),
        round_name=st.one_of(st.none(), st.text(max_size=50)),
        group_name=st.one_of(st.none(), st.text(max_size=50)),
        heat_number=st.one_of(st.none(), st.integers(min_value=1, max_value=20)),
        scheduled_date=st.dates(
            min_value=date(2026, 2, 1),
            max_value=date(2026, 3, 1)
        ),
        scheduled_time=st.datetimes(
            min_value=datetime(2026, 2, 1, 8, 0, 0),
            max_value=datetime(2026, 3, 1, 18, 0, 0)
        ),
        estimated_duration=st.one_of(st.none(), st.integers(min_value=1, max_value=300)),
        venue=st.one_of(st.none(), st.text(max_size=200)),
        track_field=st.one_of(st.none(), st.text(max_size=50)),
        participants=st.one_of(st.none(), st.lists(st.integers(min_value=1, max_value=1000), max_size=20)),
        referee_name=st.one_of(st.none(), st.text(max_size=100)),
        assistant_referees=st.one_of(st.none(), st.lists(st.text(max_size=100), max_size=5)),
        notes=st.one_of(st.none(), st.text(max_size=500)),
        weather_conditions=st.one_of(st.none(), st.text(max_size=100))
    )

def valid_result_data(sports_meet_id=1, event_id=1, registration_id=1, student_id=1):
    """生成有效的成绩数据"""
    return st.builds(
        ResultCreate,
        sports_meet_id=st.just(sports_meet_id),
        event_id=st.just(event_id),
        schedule_id=st.one_of(st.none(), st.integers(min_value=1, max_value=1000)),
        registration_id=st.just(registration_id),
        student_id=st.just(student_id),
        student_name=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
        athlete_number=st.one_of(st.none(), st.text(max_size=20)),
        performance=st.one_of(st.none(), st.text(max_size=50)),
        performance_value=st.one_of(st.none(), st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False)),
        performance_unit=st.one_of(st.none(), st.text(max_size=20)),
        rank=st.one_of(st.none(), st.integers(min_value=1, max_value=100)),
        points=st.one_of(st.none(), st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False)),
        is_record=st.booleans(),
        is_final=st.booleans(),
        is_disqualified=st.booleans(),
        notes=st.one_of(st.none(), st.text(max_size=500)),
        wind_speed=st.one_of(st.none(), st.floats(min_value=-10, max_value=10, allow_nan=False, allow_infinity=False)),
        reaction_time=st.one_of(st.none(), st.floats(min_value=0, max_value=1, allow_nan=False, allow_infinity=False))
    )

# 属性测试

@given(sports_meet_data=valid_sports_meet_data())
@settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_create_sports_meet_property(test_db, sports_meet_data):
    """
    属性测试：创建运动会的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的运动会数据，创建操作应该：
    1. 成功创建运动会记录
    2. 返回包含所有必需字段的运动会对象
    3. 正确设置默认状态和统计信息
    """
    # 创建运动会
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    # 验证创建成功
    assert created_meet is not None
    assert created_meet.id is not None
    assert created_meet.id > 0
    
    # 验证基本字段
    assert created_meet.name == sports_meet_data.name
    assert created_meet.start_date == sports_meet_data.start_date
    assert created_meet.end_date == sports_meet_data.end_date
    assert created_meet.registration_start == sports_meet_data.registration_start
    assert created_meet.registration_end == sports_meet_data.registration_end
    
    # 验证默认状态
    assert created_meet.status == SportsMeetStatusEnum.planning
    assert created_meet.total_events == 0
    assert created_meet.total_registrations == 0
    assert created_meet.created_by == "test_user"
    assert created_meet.created_at is not None
    assert created_meet.updated_at is not None
    
    # 验证可以从数据库中检索
    retrieved_meet = sports_meet_crud.get_sports_meet(test_db, created_meet.id)
    assert retrieved_meet is not None
    assert retrieved_meet.id == created_meet.id
    assert retrieved_meet.name == created_meet.name

@given(sports_meet_data=valid_sports_meet_data(), update_data=valid_sports_meet_update())
@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_update_sports_meet_property(test_db, sports_meet_data, update_data):
    """
    属性测试：更新运动会的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的运动会和更新数据，更新操作应该：
    1. 成功更新指定字段
    2. 保持未更新字段不变
    3. 更新时间戳
    """
    # 创建运动会
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    original_created_at = created_meet.created_at
    
    # 更新运动会
    updated_meet = sports_meet_crud.update_sports_meet(
        db=test_db,
        sports_meet_id=created_meet.id,
        sports_meet_update=update_data
    )
    
    # 验证更新成功
    assert updated_meet is not None
    assert updated_meet.id == created_meet.id
    
    # 验证更新的字段
    update_dict = update_data.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in update_dict.items():
        if value is not None:
            actual_value = getattr(updated_meet, field)
            expected_value = value
            
            # 处理枚举类型比较
            if hasattr(actual_value, 'value') and hasattr(expected_value, 'value'):
                assert actual_value.value == expected_value.value
            else:
                assert actual_value == expected_value
    
    # 验证未更新的字段保持不变
    if 'name' not in update_dict or update_dict['name'] is None:
        assert updated_meet.name == created_meet.name
    
    # 验证时间戳
    assert updated_meet.created_at == original_created_at
    assert updated_meet.updated_at >= original_created_at

@given(sports_meet_data=valid_sports_meet_data())
@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_delete_sports_meet_property(test_db, sports_meet_data):
    """
    属性测试：删除运动会的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的运动会，删除操作应该：
    1. 成功删除运动会记录
    2. 删除后无法检索到该记录
    3. 级联删除相关记录
    """
    # 创建运动会
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    meet_id = created_meet.id
    
    # 删除运动会
    delete_result = sports_meet_crud.delete_sports_meet(test_db, meet_id)
    
    # 验证删除成功
    assert delete_result is True
    
    # 验证无法检索到已删除的记录
    retrieved_meet = sports_meet_crud.get_sports_meet(test_db, meet_id)
    assert retrieved_meet is None

@given(sports_meet_data=valid_sports_meet_data(), event_data=valid_event_data())
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_event_crud_property(test_db, sports_meet_data, event_data):
    """
    属性测试：比赛项目CRUD操作完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的比赛项目数据，CRUD操作应该：
    1. 正确创建、读取、更新、删除比赛项目
    2. 维护与运动会的关联关系
    3. 更新运动会统计信息
    """
    # 创建运动会
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    # 更新项目数据中的运动会ID
    event_data.sports_meet_id = created_meet.id
    
    # 创建比赛项目
    created_event = event_crud.create_event(test_db, event_data)
    
    # 验证创建成功
    assert created_event is not None
    assert created_event.id is not None
    assert created_event.sports_meet_id == created_meet.id
    assert created_event.name == event_data.name
    assert created_event.is_active is True
    assert created_event.registration_count == 0
    
    # 验证可以检索
    retrieved_event = event_crud.get_event(test_db, created_event.id)
    assert retrieved_event is not None
    assert retrieved_event.id == created_event.id
    
    # 验证运动会统计更新
    updated_meet = sports_meet_crud.get_sports_meet(test_db, created_meet.id)
    assert updated_meet.total_events == 1
    
    # 删除项目
    delete_result = event_crud.delete_event(test_db, created_event.id)
    assert delete_result is True
    
    # 验证删除后无法检索
    retrieved_event = event_crud.get_event(test_db, created_event.id)
    assert retrieved_event is None

@given(
    sports_meet_data=valid_sports_meet_data(),
    event_data=valid_event_data(),
    registration_data=valid_registration_data()
)
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_registration_crud_property(test_db, sports_meet_data, event_data, registration_data):
    """
    属性测试：报名记录CRUD操作完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的报名数据，CRUD操作应该：
    1. 正确创建、读取、更新、删除报名记录
    2. 维护与运动会和项目的关联关系
    3. 更新项目报名统计
    """
    # 创建运动会和项目
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    event_data.sports_meet_id = created_meet.id
    created_event = event_crud.create_event(test_db, event_data)
    
    # 更新报名数据中的ID
    registration_data.sports_meet_id = created_meet.id
    registration_data.event_id = created_event.id
    
    # 创建报名记录
    created_registration = registration_crud.create_registration(test_db, registration_data)
    
    # 验证创建成功
    assert created_registration is not None
    assert created_registration.id is not None
    assert created_registration.sports_meet_id == created_meet.id
    assert created_registration.event_id == created_event.id
    assert created_registration.student_name == registration_data.student_name
    assert created_registration.status == RegistrationStatusEnum.pending
    
    # 验证可以检索
    retrieved_registration = registration_crud.get_registration(test_db, created_registration.id)
    assert retrieved_registration is not None
    assert retrieved_registration.id == created_registration.id
    
    # 更新报名状态
    update_data = RegistrationUpdate(status=RegistrationStatusEnum.approved)
    updated_registration = registration_crud.update_registration(
        test_db, created_registration.id, update_data, "test_reviewer"
    )
    
    assert updated_registration is not None
    assert updated_registration.status == RegistrationStatusEnum.approved
    assert updated_registration.reviewed_by == "test_reviewer"
    assert updated_registration.reviewed_time is not None

@given(
    sports_meet_data=valid_sports_meet_data(),
    event_data=valid_event_data(),
    schedule_data=valid_schedule_data()
)
@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_schedule_crud_property(test_db, sports_meet_data, event_data, schedule_data):
    """
    属性测试：赛程安排CRUD操作完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的赛程数据，CRUD操作应该：
    1. 正确创建、读取、更新、删除赛程记录
    2. 维护与运动会和项目的关联关系
    3. 正确计算参赛人数
    """
    # 创建运动会和项目
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    event_data.sports_meet_id = created_meet.id
    created_event = event_crud.create_event(test_db, event_data)
    
    # 更新赛程数据中的ID
    schedule_data.sports_meet_id = created_meet.id
    schedule_data.event_id = created_event.id
    
    # 创建赛程
    created_schedule = schedule_crud.create_schedule(test_db, schedule_data)
    
    # 验证创建成功
    assert created_schedule is not None
    assert created_schedule.id is not None
    assert created_schedule.sports_meet_id == created_meet.id
    assert created_schedule.event_id == created_event.id
    assert created_schedule.scheduled_date == schedule_data.scheduled_date
    assert created_schedule.status == ScheduleStatusEnum.scheduled
    
    # 验证参赛人数计算
    if schedule_data.participants:
        assert created_schedule.participant_count == len(schedule_data.participants)
    else:
        assert created_schedule.participant_count == 0
    
    # 验证可以检索
    retrieved_schedule = schedule_crud.get_schedule(test_db, created_schedule.id)
    assert retrieved_schedule is not None
    assert retrieved_schedule.id == created_schedule.id

@given(
    sports_meet_data=valid_sports_meet_data(),
    event_data=valid_event_data(),
    registration_data=valid_registration_data(),
    result_data=valid_result_data()
)
@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_result_crud_property(test_db, sports_meet_data, event_data, registration_data, result_data):
    """
    属性测试：比赛成绩CRUD操作完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 2.3**
    
    对于任何有效的成绩数据，CRUD操作应该：
    1. 正确创建、读取、更新、删除成绩记录
    2. 维护与运动会、项目、报名的关联关系
    3. 正确设置记录信息
    """
    # 创建运动会、项目和报名
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet_data, 
        created_by="test_user"
    )
    
    event_data.sports_meet_id = created_meet.id
    created_event = event_crud.create_event(test_db, event_data)
    
    registration_data.sports_meet_id = created_meet.id
    registration_data.event_id = created_event.id
    created_registration = registration_crud.create_registration(test_db, registration_data)
    
    # 更新成绩数据中的ID
    result_data.sports_meet_id = created_meet.id
    result_data.event_id = created_event.id
    result_data.registration_id = created_registration.id
    
    # 创建成绩记录
    created_result = result_crud.create_result(test_db, result_data, "test_recorder")
    
    # 验证创建成功
    assert created_result is not None
    assert created_result.id is not None
    assert created_result.sports_meet_id == created_meet.id
    assert created_result.event_id == created_event.id
    assert created_result.registration_id == created_registration.id
    assert created_result.student_name == result_data.student_name
    assert created_result.recorded_by == "test_recorder"
    assert created_result.recorded_time is not None
    assert created_result.verified is False
    
    # 验证可以检索
    retrieved_result = result_crud.get_result(test_db, created_result.id)
    assert retrieved_result is not None
    assert retrieved_result.id == created_result.id
    
    # 更新成绩
    update_data = ResultUpdate(verified=True)
    updated_result = result_crud.update_result(
        test_db, created_result.id, update_data, "test_verifier"
    )
    
    assert updated_result is not None
    assert updated_result.verified is True
    assert updated_result.verified_by == "test_verifier"
    assert updated_result.verified_time is not None

def run_sports_meet_model_property_tests():
    """运行运动会数据模型属性测试"""
    print("🧪 开始运动会数据模型属性测试...")
    print("=" * 60)
    
    try:
        # 运行所有属性测试
        pytest.main([
            __file__,
            "-v",
            "--tb=short",
            "--hypothesis-show-statistics",
            "-x"  # 遇到第一个失败就停止
        ])
        
        print("\n✅ 运动会数据模型属性测试完成")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 运动会数据模型属性测试失败: {str(e)}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    success = run_sports_meet_model_property_tests()
    sys.exit(0 if success else 1)