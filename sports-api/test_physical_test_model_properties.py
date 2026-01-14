#!/usr/bin/env python3
"""
体测数据模型属性测试
Property-Based Testing for PhysicalTest model CRUD operations

**功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
**验证需求: 需求 1.3**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from hypothesis.stateful import RuleBasedStateMachine, Bundle, rule, initialize, invariant
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, datetime
import tempfile
import os
import sys

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Base
from models import PhysicalTest, Student, Class as ClassModel, User
from crud import physical_test_crud
from schemas import PhysicalTestCreate, PhysicalTestUpdate

# 测试数据库设置
@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库"""
    # 使用内存数据库
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # 创建测试用户
    test_user = User(
        id=1,
        username="test_user",
        real_name="测试用户",
        email="test@example.com",
        hashed_password="hashed_password"
    )
    db.add(test_user)
    
    # 创建测试班级
    test_class = ClassModel(
        id=1,
        class_name="测试班级",
        grade="小学一年级",
        grade_code="G01",  # 添加必需的grade_code
        academic_year="2024-2025",
        start_date=date(2024, 9, 1)  # 添加必需的start_date
    )
    db.add(test_class)
    
    # 创建测试学生
    test_student = Student(
        id=1,
        student_no="20240001",  # 添加必需的student_no
        real_name="测试学生",
        gender="male",
        education_id="20240001",
        enrollment_date=date(2024, 9, 1)  # 添加必需的enrollment_date
    )
    db.add(test_student)
    
    db.commit()
    
    yield db
    
    db.close()

# Hypothesis策略定义
def valid_physical_test_data():
    """生成有效的体测数据"""
    return st.builds(
        PhysicalTestCreate,
        student_id=st.just(1),  # 使用测试学生ID
        class_id=st.just(1),    # 使用测试班级ID
        test_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        test_type=st.sampled_from(["期中", "期末", "日常"]),
        height=st.floats(min_value=100.0, max_value=200.0, allow_nan=False, allow_infinity=False),
        weight=st.floats(min_value=20.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        vital_capacity=st.integers(min_value=1000, max_value=5000),
        run_50m=st.floats(min_value=5.0, max_value=15.0, allow_nan=False, allow_infinity=False),
        run_800m=st.integers(min_value=120, max_value=600),
        run_1000m=st.integers(min_value=180, max_value=800),
        sit_and_reach=st.floats(min_value=-20.0, max_value=30.0, allow_nan=False, allow_infinity=False),
        standing_long_jump=st.integers(min_value=50, max_value=300),
        pull_up=st.integers(min_value=0, max_value=50),
        skip_rope=st.integers(min_value=50, max_value=300)
    )

def valid_physical_test_update():
    """生成有效的体测更新数据"""
    return st.builds(
        PhysicalTestUpdate,
        test_date=st.one_of(st.none(), st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31))),
        test_type=st.one_of(st.none(), st.sampled_from(["期中", "期末", "日常"])),
        height=st.one_of(st.none(), st.floats(min_value=100.0, max_value=200.0, allow_nan=False, allow_infinity=False)),
        weight=st.one_of(st.none(), st.floats(min_value=20.0, max_value=100.0, allow_nan=False, allow_infinity=False)),
        vital_capacity=st.one_of(st.none(), st.integers(min_value=1000, max_value=5000)),
        run_50m=st.one_of(st.none(), st.floats(min_value=5.0, max_value=15.0, allow_nan=False, allow_infinity=False)),
        is_approved=st.one_of(st.none(), st.booleans()),
        approved_by=st.one_of(st.none(), st.text(min_size=1, max_size=50))
    )

class PhysicalTestCRUDStateMachine(RuleBasedStateMachine):
    """体测CRUD操作状态机测试"""
    
    def __init__(self):
        super().__init__()
        # 使用内存数据库
        self.engine = create_engine("sqlite:///:memory:", echo=False)
        Base.metadata.create_all(self.engine)
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.db = SessionLocal()
        
        # 创建测试数据
        self._setup_test_data()
        
        self.created_tests = {}  # 存储创建的测试记录
    
    def _setup_test_data(self):
        """设置测试数据"""
        # 创建测试用户
        test_user = User(
            id=1,
            username="test_user",
            real_name="测试用户",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        self.db.add(test_user)
        
        # 创建测试班级
        test_class = ClassModel(
            id=1,
            class_name="测试班级",
            grade="小学一年级",
            grade_code="G01",  # 添加必需的grade_code
            academic_year="2024-2025",
            start_date=date(2024, 9, 1)  # 添加必需的start_date
        )
        self.db.add(test_class)
        
        # 创建测试学生
        test_student = Student(
            id=1,
            student_no="20240001",  # 添加必需的student_no
            real_name="测试学生",
            gender="male",
            education_id="20240001",
            enrollment_date=date(2024, 9, 1)  # 添加必需的enrollment_date
        )
        self.db.add(test_student)
        
        self.db.commit()
    
    test_ids = Bundle('test_ids')
    
    @rule(target=test_ids, test_data=valid_physical_test_data())
    def create_test(self, test_data):
        """创建体测记录"""
        try:
            created_test = physical_test_crud.create_physical_test(self.db, test_data)
            assert created_test is not None
            assert created_test.id is not None
            assert created_test.student_id == test_data.student_id
            assert created_test.total_score is not None  # 应该自动计算总分
            assert created_test.grade is not None       # 应该自动计算等级
            
            self.created_tests[created_test.id] = created_test
            return created_test.id
        except Exception as e:
            pytest.fail(f"创建体测记录失败: {e}")
    
    @rule(test_id=test_ids)
    def read_test(self, test_id):
        """读取体测记录"""
        test = physical_test_crud.get_physical_test(self.db, test_id)
        assert test is not None
        assert test.id == test_id
        assert test.id in self.created_tests
        
        # 验证数据完整性
        original = self.created_tests[test_id]
        assert test.student_id == original.student_id
        assert test.test_date == original.test_date
    
    @rule(test_id=test_ids, update_data=valid_physical_test_update())
    def update_test(self, test_id):
        """更新体测记录"""
        # 生成更新数据
        update_data = PhysicalTestUpdate(
            height=150.0,
            weight=45.0,
            is_approved=True,
            approved_by="测试审核员"
        )
        
        updated_test = physical_test_crud.update_physical_test(self.db, test_id, update_data)
        assert updated_test is not None
        assert updated_test.id == test_id
        assert updated_test.height == 150.0
        assert updated_test.weight == 45.0
        assert updated_test.is_approved == True
        assert updated_test.approved_by == "测试审核员"
        
        # 更新本地记录
        self.created_tests[test_id] = updated_test
    
    @rule(test_id=test_ids)
    def delete_test(self, test_id):
        """删除体测记录"""
        success = physical_test_crud.delete_physical_test(self.db, test_id)
        assert success == True
        
        # 验证删除后无法读取
        deleted_test = physical_test_crud.get_physical_test(self.db, test_id)
        assert deleted_test is None
        
        # 从本地记录中移除
        if test_id in self.created_tests:
            del self.created_tests[test_id]
    
    @invariant()
    def database_consistency(self):
        """数据库一致性检查"""
        # 检查所有记录的数据完整性
        for test_id, test in self.created_tests.items():
            db_test = physical_test_crud.get_physical_test(self.db, test_id)
            if db_test:  # 如果记录还存在
                assert db_test.student_id is not None
                assert db_test.total_score is not None
                assert db_test.grade is not None
    
    def teardown(self):
        """清理资源"""
        if hasattr(self, 'db'):
            self.db.close()

# 基本属性测试
@given(test_data=valid_physical_test_data())
@settings(max_examples=100, deadline=None)
def test_create_physical_test_property(test_db, test_data):
    """
    属性测试：创建体测记录的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 1.3**
    """
    # 创建体测记录
    created_test = physical_test_crud.create_physical_test(test_db, test_data)
    
    # 验证创建结果
    assert created_test is not None
    assert created_test.id is not None
    assert created_test.student_id == test_data.student_id
    assert created_test.class_id == test_data.class_id
    assert created_test.test_date == test_data.test_date
    
    # 验证自动计算的字段
    assert created_test.total_score is not None
    assert created_test.grade is not None
    assert created_test.grade in ["A", "B", "C", "D"]
    
    # 验证时间戳
    assert created_test.created_at is not None
    assert created_test.updated_at is not None

@given(test_data=valid_physical_test_data(), update_data=valid_physical_test_update())
@settings(max_examples=50, deadline=None)
def test_update_physical_test_property(test_db, test_data, update_data):
    """
    属性测试：更新体测记录的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 1.3**
    """
    # 先创建记录
    created_test = physical_test_crud.create_physical_test(test_db, test_data)
    original_id = created_test.id
    
    # 更新记录
    updated_test = physical_test_crud.update_physical_test(test_db, original_id, update_data)
    
    # 验证更新结果
    assert updated_test is not None
    assert updated_test.id == original_id
    
    # 验证更新的字段
    update_dict = update_data.dict(exclude_unset=True)
    for field, value in update_dict.items():
        if value is not None:
            assert getattr(updated_test, field) == value
    
    # 验证未更新的字段保持不变
    assert updated_test.student_id == created_test.student_id
    assert updated_test.class_id == created_test.class_id
    
    # 验证自动重新计算的字段
    assert updated_test.total_score is not None
    assert updated_test.grade is not None

@given(test_data=valid_physical_test_data())
@settings(max_examples=50, deadline=None)
def test_delete_physical_test_property(test_db, test_data):
    """
    属性测试：删除体测记录的完整性
    
    **功能: sports-systems-v2-integration, 属性 2: 实体CRUD操作完整性**
    **验证需求: 需求 1.3**
    """
    # 先创建记录
    created_test = physical_test_crud.create_physical_test(test_db, test_data)
    test_id = created_test.id
    
    # 验证记录存在
    existing_test = physical_test_crud.get_physical_test(test_db, test_id)
    assert existing_test is not None
    
    # 删除记录
    delete_success = physical_test_crud.delete_physical_test(test_db, test_id)
    assert delete_success == True
    
    # 验证记录已删除
    deleted_test = physical_test_crud.get_physical_test(test_db, test_id)
    assert deleted_test is None
    
    # 验证重复删除返回False
    delete_again = physical_test_crud.delete_physical_test(test_db, test_id)
    assert delete_again == False

# 状态机测试
TestPhysicalTestCRUD = PhysicalTestCRUDStateMachine.TestCase

if __name__ == "__main__":
    # 运行基本测试
    print("运行体测数据模型属性测试...")
    
    # 创建测试数据库
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # 设置测试数据
    test_user = User(id=1, username="test", real_name="测试", email="test@test.com", hashed_password="hash")
    test_class = ClassModel(id=1, class_name="测试班", grade="小学一年级", grade_code="G01", academic_year="2024-2025", start_date=date(2024, 9, 1))
    test_student = Student(id=1, student_no="20240001", real_name="测试学生", gender="male", education_id="20240001", enrollment_date=date(2024, 9, 1))
    
    db.add_all([test_user, test_class, test_student])
    db.commit()
    
    # 运行简单测试
    test_data = PhysicalTestCreate(
        student_id=1,
        class_id=1,
        test_date=date(2024, 6, 1),
        test_type="期中",
        height=150.0,
        weight=45.0,
        vital_capacity=2500,
        run_50m=8.5,
        sit_and_reach=10.0,
        skip_rope=120
    )
    
    try:
        # 测试创建
        created = physical_test_crud.create_physical_test(db, test_data)
        print(f"✓ 创建测试通过，ID: {created.id}, 总分: {created.total_score}, 等级: {created.grade}")
        
        # 测试读取
        read_test = physical_test_crud.get_physical_test(db, created.id)
        assert read_test is not None
        print(f"✓ 读取测试通过")
        
        # 测试更新
        update_data = PhysicalTestUpdate(height=155.0, is_approved=True, approved_by="测试员")
        updated = physical_test_crud.update_physical_test(db, created.id, update_data)
        assert updated.height == 155.0
        assert updated.is_approved == True
        print(f"✓ 更新测试通过")
        
        # 测试删除
        deleted = physical_test_crud.delete_physical_test(db, created.id)
        assert deleted == True
        print(f"✓ 删除测试通过")
        
        print("\n🎉 所有基本属性测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
    finally:
        db.close()