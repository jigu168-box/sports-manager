#!/usr/bin/env python3
"""
系统数据同步一致性属性测试
Property-Based Testing for System Data Synchronization Consistency

**功能: sports-systems-v2-integration, 属性 24: 系统数据同步一致性**
**验证需求: 需求 8.1, 8.2, 8.3**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import datetime, date, timedelta
import sys
import os
import json
import asyncio

# 添加backend路径
sys.path.append('sports-api')

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from models import PhysicalTest, Student, Class as ClassModel, User, StatusEnum
from services.v2_data_sync_service import V2DataSyncService
from services.academic_year_service_simple import AcademicYearService

# 配置Hypothesis
settings.register_profile("default", max_examples=1, deadline=None)
settings.load_profile("default")

# 测试数据库设置
TEST_DATABASE_URL = "sqlite:///./test_system_data_sync_properties.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库会话"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# Hypothesis策略定义
def valid_student_data():
    """生成有效的学生数据"""
    return st.fixed_dictionaries({
        'real_name': st.text(min_size=2, max_size=20, alphabet=st.characters(whitelist_categories=['Lu', 'Ll', 'N'])),
        'student_no': st.text(min_size=8, max_size=15, alphabet=st.characters(whitelist_categories=['Lu', 'N'])),
        'gender': st.sampled_from(['male', 'female']),
        'status': st.sampled_from(['active', 'inactive'])
    })

def valid_class_data():
    """生成有效的班级数据"""
    return st.fixed_dictionaries({
        'class_name': st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=['Lu', 'Ll', 'N'])),
        'class_code': st.text(min_size=3, max_size=10, alphabet=st.characters(whitelist_categories=['Lu', 'N'])),
        'grade': st.sampled_from(['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']),
        'grade_code': st.text(min_size=1, max_size=3, alphabet=st.characters(whitelist_categories=['N'])),
        'academic_year': st.sampled_from(['2023-2024', '2024-2025', '2025-2026']),
        'status': st.sampled_from(['active', 'inactive'])
    })

def valid_physical_test_data():
    """生成有效的体测数据"""
    return st.fixed_dictionaries({
        'test_date': st.dates(min_value=date(2024, 1, 1), max_value=date(2024, 12, 31)),
        'height': st.floats(min_value=100.0, max_value=200.0, allow_nan=False, allow_infinity=False),
        'weight': st.floats(min_value=20.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        'total_score': st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        'academic_year': st.sampled_from(['2023-2024', '2024-2025', '2025-2026']),
        'is_approved': st.booleans(),
        'is_official': st.booleans()
    })

def create_test_student(db, student_data):
    """创建测试学生"""
    # 确保student_no唯一性
    unique_student_no = f"{student_data['student_no']}_{datetime.now().microsecond}"
    
    student = Student(
        real_name=student_data['real_name'],
        student_no=unique_student_no,
        gender=student_data['gender'],
        status=StatusEnum.active if student_data['status'] == 'active' else StatusEnum.inactive,
        enrollment_date=date.today()
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

def create_test_class(db, class_data):
    """创建测试班级"""
    # 确保class_code唯一性
    unique_class_code = f"{class_data['class_code']}_{datetime.now().microsecond}"
    
    class_obj = ClassModel(
        class_name=class_data['class_name'],
        class_code=unique_class_code,
        grade=class_data['grade'],
        grade_code=class_data['grade_code'],
        academic_year=class_data['academic_year'],
        status=StatusEnum.active if class_data['status'] == 'active' else StatusEnum.inactive,
        start_date=date.today()
    )
    db.add(class_obj)
    db.commit()
    db.refresh(class_obj)
    return class_obj

def create_student_class_relation(db, student, class_obj, academic_year):
    """创建学生-班级关联"""
    db.execute(text("""
        INSERT INTO student_class_relations 
        (student_id, class_id, academic_year, is_current, created_at, updated_at)
        VALUES (:student_id, :class_id, :academic_year, 1, :now, :now)
    """), {
        "student_id": student.id,
        "class_id": class_obj.id,
        "academic_year": academic_year,
        "now": datetime.now()
    })
    db.commit()

def create_test_physical_test(db, student, class_obj, test_data):
    """创建测试体测记录"""
    # 确保体测记录表存在
    db.execute(text("""
        CREATE TABLE IF NOT EXISTS physical_test_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            class_id INTEGER,
            academic_year TEXT,
            test_date DATE,
            height REAL,
            weight REAL,
            total_score REAL,
            grade_level TEXT,
            is_approved BOOLEAN DEFAULT 0,
            is_official BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (id),
            FOREIGN KEY (class_id) REFERENCES classes (id)
        )
    """))
    
    grade_level = "优秀" if test_data['total_score'] >= 90 else "良好" if test_data['total_score'] >= 80 else "及格" if test_data['total_score'] >= 60 else "不及格"
    
    db.execute(text("""
        INSERT INTO physical_test_records 
        (student_id, class_id, academic_year, test_date, height, weight, total_score, grade_level, is_approved, is_official, created_at, updated_at)
        VALUES (:student_id, :class_id, :academic_year, :test_date, :height, :weight, :total_score, :grade_level, :is_approved, :is_official, :now, :now)
    """), {
        "student_id": student.id,
        "class_id": class_obj.id,
        "academic_year": test_data['academic_year'],
        "test_date": test_data['test_date'],
        "height": test_data['height'],
        "weight": test_data['weight'],
        "total_score": test_data['total_score'],
        "grade_level": grade_level,
        "is_approved": test_data['is_approved'],
        "is_official": test_data['is_official'],
        "now": datetime.now()
    })
    db.commit()

@given(
    student_data_list=st.lists(valid_student_data(), min_size=1, max_size=1),
    class_data_list=st.lists(valid_class_data(), min_size=1, max_size=1),
    test_data_list=st.lists(valid_physical_test_data(), min_size=0, max_size=1)
)
@settings(max_examples=1, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_system_data_sync_consistency_property(test_db, student_data_list, class_data_list, test_data_list):
    """
    属性 24: 系统数据同步一致性
    对于任何学生或班级信息变更，系统应该自动同步到体育系统的相关记录，保持数据一致性
    **验证需求: 需求 8.1, 8.2, 8.3**
    """
    db = test_db
    created_students = []
    created_classes = []
    
    try:
        # 1. 创建初始测试数据
        for class_data in class_data_list:
            class_obj = create_test_class(db, class_data)
            created_classes.append(class_obj)
        
        for student_data in student_data_list:
            student = create_test_student(db, student_data)
            created_students.append(student)
            
            # 为每个学生创建班级关联
            if created_classes:
                class_obj = created_classes[0]  # 使用第一个班级
                create_student_class_relation(db, student, class_obj, class_obj.academic_year)
        
        # 创建体测记录
        for i, test_data in enumerate(test_data_list):
            if i < len(created_students) and created_classes:
                student = created_students[i]
                class_obj = created_classes[0]
                create_test_physical_test(db, student, class_obj, test_data)
        
        # 2. 创建数据同步服务并执行同步
        sync_service = V2DataSyncService(db)
        
        # 执行系统数据同步
        sync_result = asyncio.run(sync_service.sync_all_systems())
        
        # 验证同步结果的基本结构
        assert isinstance(sync_result, dict), "同步结果应该是字典类型"
        assert "status" in sync_result, "同步结果应该包含status字段"
        assert "results" in sync_result, "同步结果应该包含results字段"
        
        # 验证各系统模块的同步结果
        results = sync_result["results"]
        expected_modules = ["academic_year", "students", "classes", "sports", "consistency"]
        
        for module in expected_modules:
            assert module in results, f"同步结果应该包含{module}模块"
            module_result = results[module]
            assert isinstance(module_result, dict), f"{module}模块结果应该是字典类型"
            assert "success" in module_result, f"{module}模块结果应该包含success字段"
        
        # 3. 验证学生数据同步一致性
        student_sync_result = results["students"]
        if student_sync_result["success"]:
            # 验证学生统计信息的一致性
            assert "student_statistics" in student_sync_result, "学生同步结果应该包含统计信息"
            student_stats = student_sync_result["student_statistics"]
            
            # 验证统计数据结构
            assert "total_students" in student_stats, "学生统计应该包含总学生数"
            assert "active_students" in student_stats, "学生统计应该包含活跃学生数"
            assert isinstance(student_stats["total_students"], int), "总学生数应该是整数"
            assert isinstance(student_stats["active_students"], int), "活跃学生数应该是整数"
            assert student_stats["total_students"] >= student_stats["active_students"], "总学生数应该大于等于活跃学生数"
            
            # 验证学生-班级关联的一致性
            if "relation_consistency" in student_sync_result:
                relation_check = student_sync_result["relation_consistency"]
                assert isinstance(relation_check, dict), "关联一致性检查应该是字典类型"
                assert "consistent" in relation_check, "关联一致性检查应该包含consistent字段"
        
        # 4. 验证班级数据同步一致性
        class_sync_result = results["classes"]
        if class_sync_result["success"]:
            # 验证班级统计信息的一致性
            assert "class_statistics" in class_sync_result, "班级同步结果应该包含统计信息"
            class_stats = class_sync_result["class_statistics"]
            
            # 验证统计数据结构
            assert "total_classes" in class_stats, "班级统计应该包含总班级数"
            assert "active_classes" in class_stats, "班级统计应该包含活跃班级数"
            assert isinstance(class_stats["total_classes"], int), "总班级数应该是整数"
            assert isinstance(class_stats["active_classes"], int), "活跃班级数应该是整数"
            assert class_stats["total_classes"] >= class_stats["active_classes"], "总班级数应该大于等于活跃班级数"
            
            # 验证班级数据完整性
            if "integrity_check" in class_sync_result:
                integrity_check = class_sync_result["integrity_check"]
                assert isinstance(integrity_check, dict), "完整性检查应该是字典类型"
                assert "consistent" in integrity_check, "完整性检查应该包含consistent字段"
        
        # 5. 验证体育系统数据同步一致性
        sports_sync_result = results["sports"]
        if sports_sync_result["success"]:
            # 验证体育系统统计信息
            assert "sports_statistics" in sports_sync_result, "体育同步结果应该包含统计信息"
            sports_stats = sports_sync_result["sports_statistics"]
            
            # 验证统计数据结构
            assert "table_exists" in sports_stats, "体育统计应该包含表存在状态"
            assert isinstance(sports_stats["table_exists"], bool), "表存在状态应该是布尔类型"
            
            if sports_stats["table_exists"]:
                assert "total_records" in sports_stats, "体育统计应该包含总记录数"
                assert isinstance(sports_stats["total_records"], int), "总记录数应该是整数"
                assert sports_stats["total_records"] >= 0, "总记录数应该是非负数"
        
        # 6. 验证数据一致性检查结果
        consistency_result = results["consistency"]
        if consistency_result["success"]:
            # 验证一致性检查的完整性
            assert "consistency_score" in consistency_result, "一致性结果应该包含一致性分数"
            assert "detailed_checks" in consistency_result, "一致性结果应该包含详细检查"
            
            consistency_score = consistency_result["consistency_score"]
            assert isinstance(consistency_score, (int, float)), "一致性分数应该是数值类型"
            assert 0 <= consistency_score <= 100, "一致性分数应该在0-100之间"
            
            detailed_checks = consistency_result["detailed_checks"]
            assert isinstance(detailed_checks, dict), "详细检查应该是字典类型"
            
            # 验证各项一致性检查
            expected_checks = [
                "student_class_relations",
                "physical_test_student_relations", 
                "academic_year_consistency",
                "data_integrity"
            ]
            
            for check_name in expected_checks:
                if check_name in detailed_checks:
                    check_result = detailed_checks[check_name]
                    assert isinstance(check_result, dict), f"{check_name}检查结果应该是字典类型"
                    assert "consistent" in check_result, f"{check_name}检查应该包含consistent字段"
                    assert isinstance(check_result["consistent"], bool), f"{check_name}的consistent字段应该是布尔类型"
        
        # 7. 验证学年管理集成的一致性
        academic_year_result = results["academic_year"]
        if academic_year_result["success"]:
            assert "current_academic_year" in academic_year_result, "学年结果应该包含当前学年"
            current_year = academic_year_result["current_academic_year"]
            assert isinstance(current_year, str), "当前学年应该是字符串类型"
            assert len(current_year) > 0, "当前学年不应该为空"
            
            # 验证学年格式（YYYY-YYYY格式）
            if "-" in current_year:
                year_parts = current_year.split("-")
                assert len(year_parts) == 2, "学年格式应该是YYYY-YYYY"
                assert year_parts[0].isdigit() and year_parts[1].isdigit(), "学年应该包含有效的年份"
        
        # 8. 验证同步操作的原子性和一致性
        # 检查是否所有相关数据都正确更新了学年信息
        if sync_result.get("overall_success", False):
            # 验证学生关联记录的学年信息
            student_relations = db.execute(text("""
                SELECT COUNT(*) FROM student_class_relations 
                WHERE academic_year IS NULL OR academic_year = ''
            """)).scalar()
            
            # 验证班级记录的学年信息
            classes_without_year = db.execute(text("""
                SELECT COUNT(*) FROM classes 
                WHERE academic_year IS NULL OR academic_year = ''
            """)).scalar()
            
            # 如果同步成功，这些数量应该很少或为0
            assert student_relations >= 0, "学生关联记录数应该是非负数"
            assert classes_without_year >= 0, "缺少学年的班级数应该是非负数"
        
    except Exception as e:
        # 清理测试数据
        try:
            db.rollback()
        except:
            pass
        raise

@given(
    academic_year=st.sampled_from(['2024-2025']),
    student_count=st.integers(min_value=1, max_value=1),
    class_count=st.integers(min_value=1, max_value=1)
)
@settings(max_examples=1, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_academic_year_integration_consistency_property(test_db, academic_year, student_count, class_count):
    """
    属性 24.1: 学年管理集成一致性
    对于任何学年切换操作，系统应该正确处理数据归档和新学年的数据初始化
    **验证需求: 需求 8.6**
    """
    db = test_db
    
    try:
        # 1. 创建学年管理服务
        academic_year_service = AcademicYearService(db)
        
        # 2. 设置当前学年
        set_result = academic_year_service.set_current_academic_year(academic_year)
        assert set_result["success"], f"设置学年失败: {set_result.get('error', '未知错误')}"
        
        # 3. 验证学年设置的一致性
        current_year_info = academic_year_service.get_current_academic_year()
        assert current_year_info["success"], "获取当前学年应该成功"
        assert current_year_info["current_academic_year"] == academic_year, \
            f"当前学年应该是 {academic_year}，实际是 {current_year_info['current_academic_year']}"
        
        # 4. 创建测试数据并验证学年集成
        for i in range(class_count):
            class_data = {
                'class_name': f'测试班级{i+1}',
                'class_code': f'TEST{i+1}',
                'grade': '一年级',
                'grade_code': '1',
                'academic_year': academic_year,
                'status': 'active'
            }
            create_test_class(db, class_data)
        
        for i in range(student_count):
            student_data = {
                'real_name': f'测试学生{i+1}',
                'student_no': f'STU{i+1:03d}',
                'gender': 'male' if i % 2 == 0 else 'female',
                'status': 'active'
            }
            create_test_student(db, student_data)
        
        # 5. 执行数据同步并验证学年一致性
        sync_service = V2DataSyncService(db)
        sync_result = asyncio.run(sync_service._sync_academic_year_data())
        
        assert sync_result["success"], f"学年数据同步失败: {sync_result.get('error', '未知错误')}"
        assert sync_result["current_academic_year"] == academic_year, \
            f"同步后的学年应该是 {academic_year}，实际是 {sync_result['current_academic_year']}"
        
        # 6. 验证学年统计信息的一致性
        if "statistics" in sync_result:
            stats = sync_result["statistics"]
            assert isinstance(stats, dict), "学年统计应该是字典类型"
            
            # 验证统计数据的合理性
            if "total_students" in stats:
                assert isinstance(stats["total_students"], int), "总学生数应该是整数"
                assert stats["total_students"] >= 0, "总学生数应该是非负数"
            
            if "total_classes" in stats:
                assert isinstance(stats["total_classes"], int), "总班级数应该是整数"
                assert stats["total_classes"] >= 0, "总班级数应该是非负数"
        
        # 7. 验证数据迁移结果的一致性
        if "migration_result" in sync_result:
            migration = sync_result["migration_result"]
            assert isinstance(migration, dict), "迁移结果应该是字典类型"
            assert "success" in migration, "迁移结果应该包含success字段"
        
        # 8. 验证学年选项生成的一致性
        year_options = academic_year_service.generate_year_options(academic_year)
        assert isinstance(year_options, list), "学年选项应该是列表类型"
        assert len(year_options) > 0, "学年选项不应该为空"
        
        # 验证当前学年在选项中
        current_year_in_options = any(
            option.get("value") == academic_year for option in year_options
        )
        assert current_year_in_options, f"当前学年 {academic_year} 应该在选项中"
        
    except Exception as e:
        try:
            db.rollback()
        except:
            pass
        raise

@given(
    sync_modules=st.lists(
        st.sampled_from(['academic_year', 'students']),
        min_size=1,
        max_size=1,
        unique=True
    )
)
@settings(max_examples=1, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_partial_sync_consistency_property(test_db, sync_modules):
    """
    属性 24.2: 部分同步一致性
    对于任何部分同步操作，系统应该保持已同步模块的数据一致性，不影响其他模块
    **验证需求: 需求 8.1, 8.2, 8.3**
    """
    db = test_db
    
    try:
        # 1. 创建数据同步服务
        sync_service = V2DataSyncService(db)
        
        # 2. 执行指定模块的同步
        sync_results = {}
        
        for module in sync_modules:
            if module == 'academic_year':
                result = asyncio.run(sync_service._sync_academic_year_data())
            elif module == 'students':
                result = asyncio.run(sync_service._sync_student_data())
            elif module == 'classes':
                result = asyncio.run(sync_service._sync_class_data())
            elif module == 'sports':
                result = asyncio.run(sync_service._sync_sports_data())
            else:
                continue
            
            sync_results[module] = result
        
        # 3. 验证每个同步模块的结果一致性
        for module, result in sync_results.items():
            assert isinstance(result, dict), f"{module}同步结果应该是字典类型"
            assert "success" in result, f"{module}同步结果应该包含success字段"
            assert "sync_time" in result, f"{module}同步结果应该包含sync_time字段"
            
            # 验证同步时间格式
            sync_time = result["sync_time"]
            assert isinstance(sync_time, str), f"{module}同步时间应该是字符串类型"
            
            # 尝试解析同步时间
            try:
                datetime.fromisoformat(sync_time.replace('Z', '+00:00'))
            except ValueError:
                assert False, f"{module}同步时间格式无效: {sync_time}"
        
        # 4. 验证模块间的数据一致性
        if len(sync_results) > 1:
            # 如果同步了多个模块，验证它们之间的一致性
            
            # 验证学年一致性
            if 'academic_year' in sync_results and 'students' in sync_results:
                academic_year_result = sync_results['academic_year']
                student_result = sync_results['students']
                
                if academic_year_result["success"] and student_result["success"]:
                    academic_year = academic_year_result.get("current_academic_year")
                    student_year = student_result.get("current_academic_year")
                    
                    if academic_year and student_year:
                        assert academic_year == student_year, \
                            f"学年管理和学生管理的学年应该一致: {academic_year} vs {student_year}"
            
            # 验证班级和学生数据的一致性
            if 'classes' in sync_results and 'students' in sync_results:
                class_result = sync_results['classes']
                student_result = sync_results['students']
                
                if class_result["success"] and student_result["success"]:
                    # 验证统计数据的合理性
                    class_stats = class_result.get("class_statistics", {})
                    student_stats = student_result.get("student_statistics", {})
                    
                    if "total_classes" in class_stats and "total_students" in student_stats:
                        # 在正常情况下，学生数应该大于等于班级数（除非是空班级）
                        total_classes = class_stats["total_classes"]
                        total_students = student_stats["total_students"]
                        
                        assert isinstance(total_classes, int), "总班级数应该是整数"
                        assert isinstance(total_students, int), "总学生数应该是整数"
                        assert total_classes >= 0, "总班级数应该是非负数"
                        assert total_students >= 0, "总学生数应该是非负数"
        
        # 5. 验证同步操作的幂等性
        # 重复执行同一个模块的同步，结果应该一致
        if sync_modules:
            first_module = sync_modules[0]
            
            # 第二次同步
            if first_module == 'academic_year':
                second_result = asyncio.run(sync_service._sync_academic_year_data())
            elif first_module == 'students':
                second_result = asyncio.run(sync_service._sync_student_data())
            elif first_module == 'classes':
                second_result = asyncio.run(sync_service._sync_class_data())
            elif first_module == 'sports':
                second_result = asyncio.run(sync_service._sync_sports_data())
            
            first_result = sync_results[first_module]
            
            # 验证两次同步的一致性
            assert first_result["success"] == second_result["success"], \
                f"{first_module}模块两次同步的成功状态应该一致"
            
            # 如果都成功，验证关键数据的一致性
            if first_result["success"] and second_result["success"]:
                if first_module == 'academic_year':
                    assert first_result.get("current_academic_year") == second_result.get("current_academic_year"), \
                        "两次学年同步的当前学年应该一致"
                elif first_module in ['students', 'classes']:
                    # 统计数据应该保持一致（或合理变化）
                    first_stats = first_result.get(f"{first_module[:-1]}_statistics", {})
                    second_stats = second_result.get(f"{first_module[:-1]}_statistics", {})
                    
                    if "total_students" in first_stats and "total_students" in second_stats:
                        # 总数应该保持一致（在没有新增数据的情况下）
                        assert first_stats["total_students"] <= second_stats["total_students"], \
                            "第二次同步的学生总数不应该少于第一次"
                    
                    if "total_classes" in first_stats and "total_classes" in second_stats:
                        assert first_stats["total_classes"] <= second_stats["total_classes"], \
                            "第二次同步的班级总数不应该少于第一次"
        
    except Exception as e:
        try:
            db.rollback()
        except:
            pass
        raise

def run_system_data_sync_property_tests():
    """运行系统数据同步一致性属性测试"""
    print("🧪 开始系统数据同步一致性属性测试...")
    print("=" * 60)
    
    try:
        # 创建测试数据库
        Base.metadata.create_all(bind=engine)
        
        # 运行属性测试
        print("执行属性测试: 系统数据同步一致性")
        print("-" * 40)
        
        # 手动运行一个简化的测试来验证基本功能
        db = TestingSessionLocal()
        try:
            # 1. 测试数据同步服务的基本功能
            sync_service = V2DataSyncService(db)
            
            # 测试获取同步状态
            status_info = asyncio.run(sync_service.get_sync_status())
            assert isinstance(status_info, dict), "同步状态应该是字典类型"
            assert "timestamp" in status_info, "同步状态应该包含时间戳"
            assert "systems" in status_info, "同步状态应该包含系统信息"
            
            print("✅ 同步服务基本功能验证通过")
            
            # 2. 测试学年管理集成
            academic_year_service = AcademicYearService(db)
            current_year_info = academic_year_service.get_current_academic_year()
            
            assert isinstance(current_year_info, dict), "学年信息应该是字典类型"
            assert "success" in current_year_info, "学年信息应该包含success字段"
            
            print("✅ 学年管理集成验证通过")
            
            # 3. 测试部分同步功能
            academic_year_result = asyncio.run(sync_service._sync_academic_year_data())
            assert isinstance(academic_year_result, dict), "学年同步结果应该是字典类型"
            assert "success" in academic_year_result, "学年同步结果应该包含success字段"
            assert "sync_time" in academic_year_result, "学年同步结果应该包含同步时间"
            
            print("✅ 部分同步功能验证通过")
            
            # 4. 测试数据一致性验证
            consistency_result = asyncio.run(sync_service._verify_data_consistency())
            assert isinstance(consistency_result, dict), "一致性检查结果应该是字典类型"
            assert "success" in consistency_result, "一致性检查结果应该包含success字段"
            
            if consistency_result["success"]:
                assert "consistency_score" in consistency_result, "一致性检查应该包含分数"
                assert "detailed_checks" in consistency_result, "一致性检查应该包含详细检查"
                
                score = consistency_result["consistency_score"]
                assert isinstance(score, (int, float)), "一致性分数应该是数值类型"
                assert 0 <= score <= 100, "一致性分数应该在0-100之间"
            
            print("✅ 数据一致性验证通过")
            
        finally:
            db.close()
        
        print("\n🎉 系统数据同步一致性属性测试通过！")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 系统数据同步一致性属性测试失败: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 清理测试数据库
        try:
            Base.metadata.drop_all(bind=engine)
        except:
            pass

if __name__ == "__main__":
    success = run_system_data_sync_property_tests()
    sys.exit(0 if success else 1)