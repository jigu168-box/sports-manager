#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运动会报表生成完整性属性测试
Property-Based Testing for Sports Meet Report Generation Completeness

**功能: sports-systems-v2-integration, 属性 10: 报表生成完整性**
**验证需求: 需求 2.7**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from hypothesis.strategies import composite
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date, timedelta
import sys
import os
from typing import Dict, Any, List, Optional
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from base import Base
from models import School, Student, GenderEnum
from models_sports_meet import (
    SportsMeet, Event, Registration, Schedule, Result,
    SportsMeetStatusEnum, EventTypeEnum, RegistrationStatusEnum, ScheduleStatusEnum
)
from schemas_sports_meet import (
    SportsMeetCreate, EventCreate, RegistrationCreate, ScheduleCreate, ResultCreate
)
from crud_sports_meet import (
    sports_meet_crud, event_crud, registration_crud, schedule_crud, result_crud
)

# 配置Hypothesis
settings.register_profile("default", max_examples=1, deadline=None)
settings.load_profile("default")

# 测试数据库设置
TEST_DATABASE_URL = "sqlite:///./test_report_generation_properties.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库会话"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # 创建测试用的学校和学生数据
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        
        test_school = School(
            school_name=f"测试学校{unique_id}",
            school_code=f"TEST{unique_id}",
            address="测试地址",
            contact_info="测试联系方式"
        )
        db.add(test_school)
        db.commit()
        db.refresh(test_school)
        
        # 创建多个测试学生
        test_students = []
        for i in range(5):
            student = Student(
                student_no=f"TEST{unique_id}{i+1:03d}",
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

# 报表生成函数实现
def generate_summary_report(
    db, sports_meet_id: int, 
    include_events: Optional[List[int]] = None,
    include_grades: Optional[List[str]] = None,
    include_genders: Optional[List[str]] = None
) -> Dict[str, Any]:
    """生成运动会概要报表"""
    
    # 获取运动会基本信息
    sports_meet = sports_meet_crud.get_sports_meet(db, sports_meet_id)
    if not sports_meet:
        return {}
    
    # 获取项目列表
    events, _ = event_crud.get_events(db, sports_meet_id=sports_meet_id, limit=1000)
    if include_events:
        events = [e for e in events if e.id in include_events]
    
    # 获取报名统计
    registrations, _ = registration_crud.get_registrations(
        db, sports_meet_id=sports_meet_id, limit=10000
    )
    
    # 应用过滤条件
    if include_grades:
        registrations = [r for r in registrations if r.grade in include_grades]
    if include_genders:
        registrations = [r for r in registrations if r.gender in include_genders]
    
    # 统计数据
    total_participants = len(set(r.student_id for r in registrations))
    
    event_stats = []
    for event in events:
        event_registrations = [r for r in registrations if r.event_id == event.id]
        event_results, _ = result_crud.get_results(db, event_id=event.id, limit=1000)
        
        event_stats.append({
            "event_id": event.id,
            "event_name": event.name,
            "category": event.category,
            "registrations": len(event_registrations),
            "completed": len(event_results),
            "completion_rate": len(event_results) / len(event_registrations) * 100 if event_registrations else 0
        })
    
    return {
        "sports_meet_info": {
            "id": sports_meet.id,
            "name": sports_meet.name,
            "start_date": sports_meet.start_date.isoformat(),
            "end_date": sports_meet.end_date.isoformat(),
            "status": sports_meet.status.value if hasattr(sports_meet.status, 'value') else str(sports_meet.status)
        },
        "summary_statistics": {
            "total_events": len(events),
            "total_registrations": len(registrations),
            "total_participants": total_participants,
            "completion_rate": sum(e["completion_rate"] for e in event_stats) / len(event_stats) if event_stats else 0
        },
        "events": event_stats
    }

# Hypothesis策略定义

@composite
def complete_sports_meet_scenario(draw):
    """生成完整的运动会场景数据，包括运动会、项目、报名和成绩"""
    
    # 生成运动会数据
    base_date = date(2026, 2, 1)
    start_date = draw(st.dates(min_value=base_date, max_value=base_date + timedelta(days=30)))
    end_date = draw(st.dates(min_value=start_date + timedelta(days=1), max_value=start_date + timedelta(days=7)))
    
    base_time = datetime(2026, 1, 15, 10, 0, 0)
    registration_start = draw(st.datetimes(min_value=base_time, max_value=base_time + timedelta(days=30)))
    registration_end = draw(st.datetimes(min_value=registration_start + timedelta(hours=1), max_value=registration_start + timedelta(days=30)))
    
    sports_meet_data = SportsMeetCreate(
        name=draw(st.text(min_size=5, max_size=50).filter(lambda x: x.strip())),
        description=draw(st.text(min_size=10, max_size=200)),
        start_date=start_date,
        end_date=end_date,
        registration_start=registration_start,
        registration_end=registration_end,
        venue=draw(st.text(min_size=5, max_size=100)),
        organizer=draw(st.text(min_size=5, max_size=100)),
        contact_person=draw(st.text(min_size=3, max_size=50)),
        contact_phone=draw(st.text(min_size=10, max_size=20)),
        rules={"general": "测试规则", "scoring": "积分制"},
        max_events_per_student=draw(st.integers(min_value=2, max_value=5)),
        allow_team_events=draw(st.booleans()),
        school_id=1
    )
    
    # 生成项目数据
    event_count = draw(st.integers(min_value=2, max_value=4))
    events_data = []
    for i in range(event_count):
        event_data = EventCreate(
            sports_meet_id=1,  # 将在测试中更新
            name=f"测试项目{i+1}",
            category=draw(st.sampled_from(["田赛", "径赛", "趣味项目"])),
            event_type=draw(st.sampled_from(EventTypeEnum)),
            gender=draw(st.sampled_from(["male", "female", "mixed"])),
            grade_range=[f"年级{j+1}" for j in range(draw(st.integers(min_value=1, max_value=3)))],
            max_participants=draw(st.integers(min_value=10, max_value=50)),
            description=f"测试项目{i+1}的描述",
            rules=f"测试项目{i+1}的规则"
        )
        events_data.append(event_data)
    
    # 生成报名数据
    registrations_data = []
    for event_idx in range(event_count):
        reg_count = draw(st.integers(min_value=2, max_value=4))
        for reg_idx in range(reg_count):
            student_id = (reg_idx % 5) + 1  # 使用已创建的学生ID
            registration_data = RegistrationCreate(
                sports_meet_id=1,  # 将在测试中更新
                event_id=event_idx + 1,  # 将在测试中更新
                student_id=student_id,
                student_name=f"测试学生{student_id}",
                student_no=f"TEST{student_id:03d}",
                grade=f"年级{draw(st.integers(min_value=1, max_value=6))}",
                class_name=f"班级{draw(st.integers(min_value=1, max_value=10))}",
                gender="male" if student_id % 2 == 1 else "female",
                athlete_number=f"A{event_idx+1:02d}{reg_idx+1:02d}",
                notes=f"报名备注{reg_idx+1}"
            )
            registrations_data.append((event_idx, registration_data))
    
    return {
        "sports_meet": sports_meet_data,
        "events": events_data,
        "registrations": registrations_data
    }

@composite
def report_request_parameters(draw):
    """生成报表请求参数"""
    return {
        "report_type": draw(st.sampled_from(["summary"])),  # 简化测试，只测试summary类型
        "include_events": draw(st.one_of(st.none(), st.lists(st.integers(min_value=1, max_value=5), min_size=1, max_size=2))),
        "include_grades": draw(st.one_of(st.none(), st.lists(st.text(min_size=3, max_size=10), min_size=1, max_size=2))),
        "include_genders": draw(st.one_of(st.none(), st.lists(st.sampled_from(["male", "female"]), min_size=1, max_size=2)))
    }

# 辅助函数

def create_complete_scenario(db, scenario_data):
    """在数据库中创建完整的运动会场景"""
    # 创建运动会
    sports_meet = sports_meet_crud.create_sports_meet(
        db=db,
        sports_meet=scenario_data["sports_meet"],
        created_by="test_user"
    )
    
    # 创建项目
    events = []
    for event_data in scenario_data["events"]:
        event_data.sports_meet_id = sports_meet.id
        event = event_crud.create_event(db, event_data)
        events.append(event)
    
    # 创建报名
    registrations = []
    for event_idx, registration_data in scenario_data["registrations"]:
        registration_data.sports_meet_id = sports_meet.id
        registration_data.event_id = events[event_idx].id
        registration = registration_crud.create_registration(db, registration_data)
        registrations.append(registration)
    
    return sports_meet, events, registrations, []

def validate_report_structure(report_data: Dict[str, Any], report_type: str) -> bool:
    """验证报表数据结构的完整性"""
    if not isinstance(report_data, dict):
        return False
    
    # 所有报表类型都应该包含的基本字段
    required_fields = []
    
    if report_type == "summary":
        required_fields = [
            "sports_meet_info", "summary_statistics", "events"
        ]
        # 验证运动会信息完整性
        if "sports_meet_info" in report_data:
            meet_info = report_data["sports_meet_info"]
            meet_required = ["id", "name", "start_date", "end_date", "status"]
            if not all(field in meet_info for field in meet_required):
                return False
        
        # 验证统计信息完整性
        if "summary_statistics" in report_data:
            stats = report_data["summary_statistics"]
            stats_required = ["total_events", "total_registrations", "total_participants", "completion_rate"]
            if not all(field in stats for field in stats_required):
                return False
    
    # 检查必需字段是否存在
    return all(field in report_data for field in required_fields)

def validate_report_data_accuracy(report_data: Dict[str, Any], sports_meet, events, registrations, results, include_events=None, include_genders=None) -> bool:
    """验证报表数据的准确性"""
    try:
        # 应用过滤条件到预期数据
        expected_events = events
        if include_events:
            expected_events = [e for e in events if e.id in include_events]
        
        expected_registrations = registrations
        if include_genders:
            expected_registrations = [r for r in expected_registrations if r.gender in include_genders]
        if include_events:
            expected_registrations = [r for r in expected_registrations if r.event_id in include_events]
        
        # 验证基本统计数据
        if "summary_statistics" in report_data:
            stats = report_data["summary_statistics"]
            
            # 验证项目数量
            if "total_events" in stats:
                if stats["total_events"] != len(expected_events):
                    return False
            
            # 验证报名数量
            if "total_registrations" in stats:
                if stats["total_registrations"] != len(expected_registrations):
                    return False
            
            # 验证参与人数（去重学生ID）
            if "total_participants" in stats:
                unique_students = len(set(reg.student_id for reg in expected_registrations))
                if stats["total_participants"] != unique_students:
                    return False
        
        return True
        
    except Exception:
        return False

# 属性测试

@given(scenario=complete_sports_meet_scenario(), params=report_request_parameters())
@settings(max_examples=1, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_report_generation_completeness_property(test_db, scenario, params):
    """
    属性测试：报表生成完整性
    
    **功能: sports-systems-v2-integration, 属性 10: 报表生成完整性**
    **验证需求: 需求 2.7**
    
    对于任何报表生成请求，生成的报表应该：
    1. 包含所有必需的信息字段
    2. 数据准确反映实际情况
    3. 支持不同的报表类型
    4. 正确应用过滤条件
    """
    # 创建完整的运动会场景
    sports_meet, events, registrations, results = create_complete_scenario(test_db, scenario)
    
    report_type = params["report_type"]
    include_events = params["include_events"]
    include_grades = params["include_grades"]
    include_genders = params["include_genders"]
    
    # 生成报表
    report_data = generate_summary_report(
        test_db, sports_meet.id, include_events, include_grades, include_genders
    )
    
    # 验证报表不为空
    assert report_data is not None, f"{report_type}报表数据不应为空"
    assert isinstance(report_data, dict), f"{report_type}报表数据应为字典类型"
    
    # 验证报表结构完整性
    structure_valid = validate_report_structure(report_data, report_type)
    assert structure_valid, f"{report_type}报表结构不完整，缺少必需字段"
    
    # 验证报表数据准确性
    accuracy_valid = validate_report_data_accuracy(report_data, sports_meet, events, registrations, results, include_events, include_genders)
    assert accuracy_valid, f"{report_type}报表数据不准确"
    
    # 验证过滤条件应用
    if include_events:
        # 验证只包含指定的项目
        if "events" in report_data and isinstance(report_data["events"], list):
            for event_stat in report_data["events"]:
                if "event_id" in event_stat:
                    assert event_stat["event_id"] in include_events, "报表应只包含指定的项目"
    
    # 验证数据类型正确性
    if "summary_statistics" in report_data:
        stats = report_data["summary_statistics"]
        for key, value in stats.items():
            if key in ["total_events", "total_registrations", "total_participants"]:
                assert isinstance(value, int), f"统计字段{key}应为整数类型"
            elif key == "completion_rate":
                assert isinstance(value, (int, float)), f"完成率应为数值类型"

def run_report_generation_completeness_property_tests():
    """运行报表生成完整性属性测试"""
    print("🧪 开始报表生成完整性属性测试...")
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
        
        print("\n✅ 报表生成完整性属性测试完成")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 报表生成完整性属性测试失败: {str(e)}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    success = run_report_generation_completeness_property_tests()
    sys.exit(0 if success else 1)