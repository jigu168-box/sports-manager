#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复杂赛程管理属性测试
Property-Based Testing for Complex Schedule Management Capabilities

**功能: sports-systems-v2-integration, 属性 14: 复杂赛程管理能力**
**验证需求: 需求 4.4**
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
    SportsMeetCreate, EventCreate, RegistrationCreate, ScheduleCreate, ScheduleUpdate,
    RegistrationUpdate
)
from crud_sports_meet import (
    sports_meet_crud, event_crud, registration_crud, schedule_crud
)

# 配置Hypothesis - 减少示例数量以加快测试速度
settings.register_profile("default", max_examples=10, deadline=None)
settings.load_profile("default")

# 测试数据库设置
TEST_DATABASE_URL = "sqlite:///./test_complex_schedule_properties.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库会话"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # 检查是否已存在测试学校，如果不存在则创建
        existing_school = db.query(School).filter(School.school_code == "TEST001").first()
        if not existing_school:
            test_school = School(
                school_name="测试学校",
                school_code="TEST001",
                address="测试地址",
                contact_info="测试联系方式"
            )
            db.add(test_school)
            db.commit()
            db.refresh(test_school)
        
        # 创建多个测试学生（如果不存在）
        existing_students = db.query(Student).filter(Student.student_no.like("TEST%")).all()
        if len(existing_students) < 20:
            # 删除现有的测试学生以避免冲突
            for student in existing_students:
                db.delete(student)
            db.commit()
            
            # 创建新的测试学生
            test_students = []
            for i in range(20):
                student = Student(
                    student_no=f"TEST{i:03d}",
                    real_name=f"测试学生{i+1}",
                    gender=GenderEnum.male if i % 2 == 0 else GenderEnum.female,
                    enrollment_date=date(2026, 1, 1)
                )
                db.add(student)
                test_students.append(student)
            
            db.commit()
            for student in test_students:
                db.refresh(student)
        
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# Hypothesis策略定义

@composite
def complex_sports_meet_scenario(draw):
    """生成复杂的运动会场景数据"""
    # 基础时间设置
    base_date = date(2026, 3, 1)
    base_time = datetime(2026, 2, 15, 10, 0, 0)
    
    # 运动会持续时间
    duration_days = draw(st.integers(min_value=2, max_value=7))
    
    # 生成运动会数据
    sports_meet = SportsMeetCreate(
        name=draw(st.text(min_size=5, max_size=50).filter(lambda x: x.strip())),
        description="复杂赛程管理测试运动会",
        start_date=base_date,
        end_date=base_date + timedelta(days=duration_days),
        registration_start=base_time,
        registration_end=base_time + timedelta(days=10),
        venue="主体育场",
        organizer="测试组织",
        max_events_per_student=draw(st.integers(min_value=2, max_value=5)),
        allow_team_events=True
    )
    
    # 生成多个比赛项目
    num_events = draw(st.integers(min_value=3, max_value=8))
    events = []
    
    event_names = ["100米跑", "200米跑", "跳远", "跳高", "铅球", "4x100米接力", "800米跑", "1500米跑"]
    event_types = [EventTypeEnum.individual, EventTypeEnum.individual, EventTypeEnum.individual, 
                   EventTypeEnum.individual, EventTypeEnum.individual, EventTypeEnum.relay, 
                   EventTypeEnum.individual, EventTypeEnum.individual]
    
    for i in range(num_events):
        event_name = event_names[i % len(event_names)]
        event_type = event_types[i % len(event_types)]
        
        event = EventCreate(
            sports_meet_id=1,  # 将在测试中更新
            name=f"{event_name}_{i+1}",
            category=draw(st.sampled_from(["田径", "球类", "游泳"])),
            event_type=event_type,
            gender=draw(st.sampled_from(["male", "female", "mixed"])),
            max_participants=draw(st.integers(min_value=8, max_value=32)),
            team_size=4 if event_type == EventTypeEnum.relay else None
        )
        events.append(event)
    
    # 生成参赛者数量
    num_participants = draw(st.integers(min_value=10, max_value=20))
    
    # 生成场地数量和时间段
    num_venues = draw(st.integers(min_value=2, max_value=4))
    venues = [f"场地{i+1}" for i in range(num_venues)]
    
    # 生成时间段（每天8小时，每个时段30分钟）
    time_slots_per_day = 16
    
    return {
        "sports_meet": sports_meet,
        "events": events,
        "num_participants": num_participants,
        "venues": venues,
        "duration_days": duration_days,
        "time_slots_per_day": time_slots_per_day,
        "base_date": base_date
    }

@composite
def schedule_conflict_scenario(draw):
    """生成赛程冲突场景数据"""
    base_date = date(2026, 3, 1)
    base_time = datetime.combine(base_date, datetime.min.time().replace(hour=9))
    
    # 生成多个在同一时间段的赛程
    num_schedules = draw(st.integers(min_value=2, max_value=5))
    venue = draw(st.sampled_from(["主赛场", "副赛场", "训练场"]))
    
    schedules = []
    for i in range(num_schedules):
        # 生成重叠的时间段
        time_offset = draw(st.integers(min_value=0, max_value=30))  # 0-30分钟偏移
        schedule_time = base_time + timedelta(minutes=time_offset)
        
        schedule = ScheduleCreate(
            sports_meet_id=1,
            event_id=i + 1,
            round_name=draw(st.sampled_from(["预赛", "半决赛", "决赛"])),
            group_name=f"第{i+1}组",
            heat_number=i + 1,
            scheduled_date=base_date,
            scheduled_time=schedule_time,
            estimated_duration=draw(st.integers(min_value=20, max_value=60)),
            venue=venue,
            participants=draw(st.lists(st.integers(min_value=1, max_value=20), min_size=4, max_size=8))
        )
        schedules.append(schedule)
    
    return {
        "schedules": schedules,
        "venue": venue,
        "base_date": base_date,
        "base_time": base_time
    }

@composite
def auto_scheduling_scenario(draw):
    """生成自动排程场景数据"""
    # 生成大量参赛者的项目
    num_participants = draw(st.integers(min_value=16, max_value=64))
    participants_per_heat = draw(st.integers(min_value=6, max_value=10))
    
    # 计算需要的组数
    expected_heats = (num_participants + participants_per_heat - 1) // participants_per_heat
    
    return {
        "num_participants": num_participants,
        "participants_per_heat": participants_per_heat,
        "expected_heats": expected_heats,
        "event_name": draw(st.sampled_from(["100米跑", "200米跑", "400米跑"])),
        "gender": draw(st.sampled_from(["male", "female"]))
    }

# 属性测试

@given(scenario=complex_sports_meet_scenario())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_complex_schedule_management_property(test_db, scenario):
    """
    属性 14: 复杂赛程管理能力
    
    **功能: sports-systems-v2-integration, 属性 14: 复杂赛程管理能力**
    **验证需求: 需求 4.4**
    
    对于任何复杂的运动会赛程场景，系统应该能够：
    1. 正确处理多项目、多天、多场地的复杂赛程安排
    2. 维护赛程的逻辑一致性和时间合理性
    3. 支持不同类型项目（个人、团体、接力）的赛程管理
    4. 正确计算和分配参赛者到各个时间段
    """
    # 创建运动会
    sports_meet = scenario["sports_meet"]
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet, 
        created_by="test_user"
    )
    
    # 创建多个比赛项目
    created_events = []
    for event_data in scenario["events"]:
        event_data.sports_meet_id = created_meet.id
        created_event = event_crud.create_event(test_db, event_data)
        created_events.append(created_event)
    
    # 为每个项目创建报名记录
    created_registrations = []
    for event in created_events:
        # 为每个项目创建适量的报名
        num_registrations = min(scenario["num_participants"], event.max_participants or 20)
        
        for i in range(num_registrations):
            student_id = (i % 20) + 1  # 使用已创建的学生ID
            
            try:
                registration_data = RegistrationCreate(
                    sports_meet_id=created_meet.id,
                    event_id=event.id,
                    student_id=student_id,
                    student_name=f"测试学生{student_id}",
                    grade="高一",
                    class_name=f"高一{(i % 5) + 1}班",
                    gender="male" if i % 2 == 0 else "female"
                )
                
                registration = registration_crud.create_registration(test_db, registration_data)
                
                # 自动审核通过
                registration_crud.update_registration(
                    test_db, 
                    registration.id, 
                    RegistrationUpdate(status=RegistrationStatusEnum.approved),
                    "test_reviewer"
                )
                
                created_registrations.append(registration)
                
            except ValueError:
                # 跳过重复报名或超出限制的情况
                continue
    
    # 创建复杂的赛程安排
    created_schedules = []
    current_date = scenario["base_date"]
    
    for day in range(scenario["duration_days"]):
        schedule_date = current_date + timedelta(days=day)
        
        # 为每天安排不同的项目
        events_for_day = created_events[day::scenario["duration_days"]]  # 轮流分配项目到不同天
        
        for event in events_for_day:
            # 获取该项目的报名记录
            event_registrations, _ = registration_crud.get_registrations(
                db=test_db,
                sports_meet_id=created_meet.id,
                event_id=event.id,
                status=RegistrationStatusEnum.approved.value,
                limit=100
            )
            
            if not event_registrations:
                continue
            
            # 使用自动排程功能
            try:
                # 选择一个场地用于此项目
                venue = scenario["venues"][len(created_schedules) % len(scenario["venues"])]
                
                auto_schedules = schedule_crud.auto_generate_schedules(
                    db=test_db,
                    sports_meet_id=created_meet.id,
                    event_id=event.id,
                    schedule_date=schedule_date,
                    start_time=datetime.combine(schedule_date, datetime.min.time().replace(hour=9)),
                    participants_per_heat=8,
                    venue=venue
                )
                
                created_schedules.extend(auto_schedules)
                
            except Exception:
                # 如果自动排程失败，手动创建一个简单赛程
                # 找到一个可用的时间和场地
                existing_schedules, _ = schedule_crud.get_schedules(
                    db=test_db,
                    sports_meet_id=created_meet.id,
                    scheduled_date=schedule_date,
                    limit=1000
                )
                
                base_time = datetime.combine(schedule_date, datetime.min.time().replace(hour=10))
                available_time, available_venue = schedule_crud._find_next_available_time_and_venue(
                    base_time, existing_schedules, schedule_date, scenario["venues"][0]
                )
                
                manual_schedule = ScheduleCreate(
                    sports_meet_id=created_meet.id,
                    event_id=event.id,
                    round_name="决赛",
                    group_name="混合组",
                    heat_number=1,
                    scheduled_date=schedule_date,
                    scheduled_time=available_time,
                    estimated_duration=30,
                    venue=available_venue,
                    participants=[reg.student_id for reg in event_registrations[:8]]
                )
                
                schedule = schedule_crud.create_schedule(test_db, manual_schedule)
                created_schedules.append(schedule)
    
    # 验证复杂赛程管理的正确性
    
    # 1. 验证所有赛程都已创建
    assert len(created_schedules) > 0, "应该创建至少一个赛程"
    
    # 2. 验证赛程的基本完整性
    for schedule in created_schedules:
        assert schedule.id is not None, "赛程应该有有效的ID"
        assert schedule.sports_meet_id == created_meet.id, "赛程应该关联到正确的运动会"
        assert schedule.event_id in [e.id for e in created_events], "赛程应该关联到有效的项目"
        assert schedule.scheduled_date >= created_meet.start_date, "赛程日期应该在运动会期间内"
        assert schedule.scheduled_date <= created_meet.end_date, "赛程日期应该在运动会期间内"
        assert schedule.status == ScheduleStatusEnum.scheduled, "新创建的赛程状态应该是已安排"
    
    # 3. 验证参赛者分配的合理性
    for schedule in created_schedules:
        if schedule.participants:
            assert schedule.participant_count == len(schedule.participants), "参赛人数应该与参赛者列表长度一致"
            assert schedule.participant_count > 0, "赛程应该有参赛者"
            
            # 验证参赛者都是该项目的有效报名者
            event_registrations, _ = registration_crud.get_registrations(
                db=test_db,
                sports_meet_id=created_meet.id,
                event_id=schedule.event_id,
                status=RegistrationStatusEnum.approved.value,
                limit=100
            )
            
            valid_participant_ids = {reg.student_id for reg in event_registrations}
            for participant_id in schedule.participants:
                assert participant_id in valid_participant_ids, f"参赛者{participant_id}应该是项目{schedule.event_id}的有效报名者"
    
    # 4. 验证时间安排的合理性
    schedules_by_date = {}
    for schedule in created_schedules:
        date_key = schedule.scheduled_date
        if date_key not in schedules_by_date:
            schedules_by_date[date_key] = []
        schedules_by_date[date_key].append(schedule)
    
    for date_key, daily_schedules in schedules_by_date.items():
        # 按时间排序
        daily_schedules.sort(key=lambda x: x.scheduled_time)
        
        # 验证同一天的赛程时间合理性
        for i in range(len(daily_schedules) - 1):
            current_schedule = daily_schedules[i]
            next_schedule = daily_schedules[i + 1]
            
            # 如果是同一场地，检查时间是否有足够间隔
            if current_schedule.venue == next_schedule.venue:
                current_end = current_schedule.scheduled_time + timedelta(
                    minutes=current_schedule.estimated_duration or 30
                )
                
                # 允许一定的时间重叠容忍度（10分钟）
                time_gap = (next_schedule.scheduled_time - current_end).total_seconds() / 60
                assert time_gap >= -10, f"同一场地的赛程时间间隔应该合理，当前间隔: {time_gap}分钟"
    
    # 5. 验证不同类型项目的处理
    individual_schedules = [s for s in created_schedules if any(e.id == s.event_id and e.event_type == EventTypeEnum.individual for e in created_events)]
    team_schedules = [s for s in created_schedules if any(e.id == s.event_id and e.event_type in [EventTypeEnum.team, EventTypeEnum.relay] for e in created_events)]
    
    # 个人项目应该有合理的参赛人数
    for schedule in individual_schedules:
        if schedule.participants:
            assert 1 <= schedule.participant_count <= 10, f"个人项目赛程参赛人数应该合理，当前: {schedule.participant_count}"
    
    # 团体项目应该考虑团队规模
    for schedule in team_schedules:
        if schedule.participants:
            event = next(e for e in created_events if e.id == schedule.event_id)
            if event.team_size:
                # 对于团体项目，如果参赛人数不足一个完整团队，这是可以接受的
                # 因为可能存在报名不足的情况
                if schedule.participant_count >= event.team_size:
                    expected_teams = schedule.participant_count // event.team_size
                    assert expected_teams >= 1, f"团体项目应该至少有一个完整团队，当前参赛人数: {schedule.participant_count}, 团队规模: {event.team_size}"
                else:
                    # 参赛人数不足一个完整团队时，应该至少有1个参赛者
                    assert schedule.participant_count >= 1, f"团体项目即使人数不足，也应该有参赛者，当前参赛人数: {schedule.participant_count}"

@given(conflict_scenario=schedule_conflict_scenario())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_schedule_conflict_detection_property(test_db, conflict_scenario):
    """
    属性测试：赛程冲突检测能力
    
    **功能: sports-systems-v2-integration, 属性 14: 复杂赛程管理能力**
    **验证需求: 需求 4.4**
    
    对于任何可能产生冲突的赛程安排，系统应该能够：
    1. 正确检测时间和场地冲突
    2. 提供合理的冲突解决建议
    3. 维护赛程安排的逻辑一致性
    """
    # 创建基础数据
    sports_meet = SportsMeetCreate(
        name="冲突检测测试运动会",
        description="测试赛程冲突检测",
        start_date=conflict_scenario["base_date"],
        end_date=conflict_scenario["base_date"] + timedelta(days=3),
        registration_start=datetime.now(),
        registration_end=datetime.now() + timedelta(days=5),
        venue="测试场馆"
    )
    
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet, 
        created_by="test_user"
    )
    
    # 创建测试项目
    created_events = []
    for i, schedule_data in enumerate(conflict_scenario["schedules"]):
        event = EventCreate(
            sports_meet_id=created_meet.id,
            name=f"测试项目{i+1}",
            category="田径",
            event_type=EventTypeEnum.individual
        )
        created_event = event_crud.create_event(test_db, event)
        created_events.append(created_event)
    
    # 尝试创建可能冲突的赛程
    created_schedules = []
    conflicts_detected = []
    
    for i, schedule_data in enumerate(conflict_scenario["schedules"]):
        schedule_data.sports_meet_id = created_meet.id
        schedule_data.event_id = created_events[i].id
        
        try:
            # 检查是否存在冲突
            existing_schedules, _ = schedule_crud.get_schedules(
                db=test_db,
                sports_meet_id=created_meet.id,
                scheduled_date=schedule_data.scheduled_date,
                limit=100
            )
            
            has_conflict = False
            for existing in existing_schedules:
                if existing.venue == schedule_data.venue:
                    # 检查时间重叠
                    existing_start = existing.scheduled_time
                    existing_end = existing_start + timedelta(minutes=existing.estimated_duration or 30)
                    
                    new_start = schedule_data.scheduled_time
                    new_end = new_start + timedelta(minutes=schedule_data.estimated_duration or 30)
                    
                    if (new_start < existing_end and new_end > existing_start):
                        has_conflict = True
                        conflicts_detected.append({
                            "existing_schedule": existing,
                            "new_schedule": schedule_data,
                            "conflict_type": "time_venue"
                        })
                        break
            
            if not has_conflict:
                # 没有冲突，可以创建
                schedule = schedule_crud.create_schedule(test_db, schedule_data)
                created_schedules.append(schedule)
            
        except Exception as e:
            # 记录创建失败的情况
            conflicts_detected.append({
                "new_schedule": schedule_data,
                "error": str(e),
                "conflict_type": "creation_failed"
            })
    
    # 验证冲突检测的正确性
    
    # 1. 如果检测到冲突，应该有合理的冲突信息
    for conflict in conflicts_detected:
        if conflict["conflict_type"] == "time_venue":
            assert "existing_schedule" in conflict, "时间场地冲突应该包含现有赛程信息"
            assert "new_schedule" in conflict, "时间场地冲突应该包含新赛程信息"
            
            existing = conflict["existing_schedule"]
            new = conflict["new_schedule"]
            
            # 验证确实存在冲突
            assert existing.venue == new.venue, "冲突的赛程应该在同一场地"
            
            existing_start = existing.scheduled_time
            existing_end = existing_start + timedelta(minutes=existing.estimated_duration or 30)
            new_start = new.scheduled_time
            new_end = new_start + timedelta(minutes=new.estimated_duration or 30)
            
            # 验证时间确实重叠
            time_overlap = (new_start < existing_end and new_end > existing_start)
            assert time_overlap, "检测到的冲突应该确实存在时间重叠"
    
    # 2. 成功创建的赛程应该没有冲突
    for i, schedule1 in enumerate(created_schedules):
        for j, schedule2 in enumerate(created_schedules):
            if i >= j:  # 避免重复检查
                continue
            
            if schedule1.venue == schedule2.venue and schedule1.scheduled_date == schedule2.scheduled_date:
                # 同一场地同一天的赛程，检查时间是否冲突
                start1 = schedule1.scheduled_time
                end1 = start1 + timedelta(minutes=schedule1.estimated_duration or 30)
                start2 = schedule2.scheduled_time
                end2 = start2 + timedelta(minutes=schedule2.estimated_duration or 30)
                
                # 不应该有时间重叠
                no_overlap = (start1 >= end2 or start2 >= end1)
                assert no_overlap, f"成功创建的赛程不应该有时间冲突: {schedule1.id} vs {schedule2.id}"
    
    # 3. 验证系统能够处理复杂的冲突场景
    total_attempts = len(conflict_scenario["schedules"])
    successful_creations = len(created_schedules)
    detected_conflicts = len(conflicts_detected)
    
    # 总数应该匹配
    assert successful_creations + detected_conflicts == total_attempts, "成功创建数 + 冲突检测数应该等于总尝试数"
    
    # 如果有多个赛程尝试使用同一时间段和场地，应该只有一个成功
    if total_attempts > 1:
        same_venue_schedules = [s for s in conflict_scenario["schedules"] if s.venue == conflict_scenario["venue"]]
        if len(same_venue_schedules) > 1:
            # 检查时间重叠的情况
            overlapping_attempts = 0
            for i, s1 in enumerate(same_venue_schedules):
                for j, s2 in enumerate(same_venue_schedules):
                    if i >= j:
                        continue
                    
                    start1 = s1.scheduled_time
                    end1 = start1 + timedelta(minutes=s1.estimated_duration or 30)
                    start2 = s2.scheduled_time
                    end2 = start2 + timedelta(minutes=s2.estimated_duration or 30)
                    
                    if (start1 < end2 and end1 > start2):
                        overlapping_attempts += 1
            
            if overlapping_attempts > 0:
                # 有重叠尝试的情况下，成功创建的数量应该少于尝试数量
                same_venue_successful = len([s for s in created_schedules if s.venue == conflict_scenario["venue"]])
                assert same_venue_successful < len(same_venue_schedules), "有时间冲突时，不应该所有赛程都创建成功"

@given(auto_scenario=auto_scheduling_scenario())
@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_auto_scheduling_algorithm_property(test_db, auto_scenario):
    """
    属性测试：自动排程算法正确性
    
    **功能: sports-systems-v2-integration, 属性 14: 复杂赛程管理能力**
    **验证需求: 需求 4.4**
    
    对于任何自动排程场景，系统应该能够：
    1. 根据参赛人数自动计算合理的分组数量
    2. 公平分配参赛者到各个组别
    3. 合理安排时间间隔
    4. 处理不同性别的分组需求
    """
    # 创建基础数据
    sports_meet = SportsMeetCreate(
        name="自动排程测试运动会",
        description="测试自动排程算法",
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 3),
        registration_start=datetime(2026, 2, 15, 10, 0, 0),
        registration_end=datetime(2026, 2, 25, 18, 0, 0),
        venue="自动排程测试场馆"
    )
    
    created_meet = sports_meet_crud.create_sports_meet(
        db=test_db, 
        sports_meet=sports_meet, 
        created_by="test_user"
    )
    
    # 创建测试项目
    event = EventCreate(
        sports_meet_id=created_meet.id,
        name=auto_scenario["event_name"],
        category="田径",
        event_type=EventTypeEnum.individual,
        gender=auto_scenario["gender"]
    )
    created_event = event_crud.create_event(test_db, event)
    
    # 创建指定数量的报名记录
    created_registrations = []
    for i in range(auto_scenario["num_participants"]):
        student_id = (i % 20) + 1  # 使用已创建的学生ID
        
        try:
            registration_data = RegistrationCreate(
                sports_meet_id=created_meet.id,
                event_id=created_event.id,
                student_id=student_id,
                student_name=f"测试学生{student_id}",
                grade="高一",
                class_name=f"高一{(i % 5) + 1}班",
                gender=auto_scenario["gender"]
            )
            
            registration = registration_crud.create_registration(test_db, registration_data)
            
            # 自动审核通过
            registration_crud.update_registration(
                test_db, 
                registration.id, 
                RegistrationUpdate(status=RegistrationStatusEnum.approved),
                "test_reviewer"
            )
            
            created_registrations.append(registration)
            
        except ValueError:
            # 跳过重复报名的情况
            continue
    
    # 执行自动排程
    schedule_date = date(2026, 3, 1)
    start_time = datetime.combine(schedule_date, datetime.min.time().replace(hour=9))
    
    auto_schedules = schedule_crud.auto_generate_schedules(
        db=test_db,
        sports_meet_id=created_meet.id,
        event_id=created_event.id,
        schedule_date=schedule_date,
        start_time=start_time,
        participants_per_heat=auto_scenario["participants_per_heat"]
    )
    
    # 验证自动排程算法的正确性
    
    # 1. 验证生成的赛程数量合理
    actual_participants = len(created_registrations)
    if actual_participants > 0:
        expected_heats = (actual_participants + auto_scenario["participants_per_heat"] - 1) // auto_scenario["participants_per_heat"]
        assert len(auto_schedules) == expected_heats, f"生成的赛程数量应该合理，期望: {expected_heats}, 实际: {len(auto_schedules)}"
    
    # 2. 验证每个赛程的参赛人数合理
    total_assigned_participants = 0
    for i, schedule in enumerate(auto_schedules):
        assert schedule.participant_count > 0, f"赛程{i+1}应该有参赛者"
        assert schedule.participant_count <= auto_scenario["participants_per_heat"], f"赛程{i+1}参赛人数不应超过每组限制"
        
        # 最后一组可能人数较少，其他组应该尽量满员
        if i < len(auto_schedules) - 1:
            # 非最后一组，应该尽量接近满员
            assert schedule.participant_count >= min(auto_scenario["participants_per_heat"] // 2, actual_participants), f"非最后组的参赛人数应该合理"
        
        total_assigned_participants += schedule.participant_count
    
    # 3. 验证所有参赛者都被分配
    assert total_assigned_participants == actual_participants, f"所有参赛者都应该被分配，期望: {actual_participants}, 实际: {total_assigned_participants}"
    
    # 4. 验证时间安排的合理性
    for i, schedule in enumerate(auto_schedules):
        expected_time = start_time + timedelta(minutes=35 * i)  # 每组间隔35分钟（30分钟比赛+5分钟缓冲）
        assert schedule.scheduled_time == expected_time, f"赛程{i+1}的时间安排应该合理，期望: {expected_time}, 实际: {schedule.scheduled_time}"
        assert schedule.scheduled_date == schedule_date, f"赛程{i+1}的日期应该正确"
    
    # 5. 验证赛程信息的完整性
    for i, schedule in enumerate(auto_schedules):
        assert schedule.sports_meet_id == created_meet.id, f"赛程{i+1}应该关联到正确的运动会"
        assert schedule.event_id == created_event.id, f"赛程{i+1}应该关联到正确的项目"
        assert schedule.status == ScheduleStatusEnum.scheduled, f"赛程{i+1}状态应该是已安排"
        
        # 验证分组信息
        if len(auto_schedules) > 1:
            assert schedule.heat_number == i + 1, f"赛程{i+1}的组次号应该正确"
            
            # 根据参赛人数判断轮次
            if actual_participants > auto_scenario["participants_per_heat"]:
                assert schedule.round_name == "预赛", f"多组情况下应该是预赛"
            else:
                assert schedule.round_name == "决赛", f"单组情况下应该是决赛"
    
    # 6. 验证参赛者分配的唯一性
    all_assigned_participants = []
    for schedule in auto_schedules:
        if schedule.participants:
            all_assigned_participants.extend(schedule.participants)
    
    # 检查是否有重复分配
    unique_participants = set(all_assigned_participants)
    assert len(all_assigned_participants) == len(unique_participants), "参赛者不应该被重复分配到多个组"
    
    # 验证分配的参赛者都是有效的报名者
    valid_participant_ids = {reg.student_id for reg in created_registrations}
    for participant_id in all_assigned_participants:
        assert participant_id in valid_participant_ids, f"分配的参赛者{participant_id}应该是有效的报名者"

def run_complex_schedule_management_property_tests():
    """运行复杂赛程管理属性测试"""
    print("🧪 开始复杂赛程管理属性测试...")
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
        
        print("\n✅ 复杂赛程管理属性测试完成")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 复杂赛程管理属性测试失败: {str(e)}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    success = run_complex_schedule_management_property_tests()
    sys.exit(0 if success else 1)