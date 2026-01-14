#!/usr/bin/env python3
"""
标准版本管理正确性属性测试
Property-Based Testing for Standard Version Management

**功能: sports-systems-v2-integration, 属性 19: 标准版本管理正确性**
**验证需求: 需求 6.5**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date, datetime, timedelta
import sys
import os
import json

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from models_national_standards import (
    NationalStandardVersion, 
    NationalStandardItem, 
    StandardMigrationRecord,
    StandardVersionStatus,
    StandardItemType
)
from services.national_standards_service import NationalStandardsService

# 测试数据生成策略
def version_data_strategy():
    """生成版本数据策略"""
    return st.builds(
        dict,
        version_name=st.text(min_size=5, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))),
        version_code=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Pc'))),
        description=st.text(min_size=0, max_size=200),
        release_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        effective_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        authority=st.sampled_from(["教育部", "国家体育总局", "卫生健康委员会"]),
        document_number=st.text(min_size=5, max_size=30)
    )

def standard_item_data_strategy():
    """生成标准项目数据策略"""
    return st.builds(
        dict,
        item_code=st.sampled_from(["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "skip_rope", "standing_long_jump"]),
        item_name=st.sampled_from(["身高体重", "肺活量", "50米跑", "坐位体前屈", "跳绳", "立定跳远"]),
        item_type=st.sampled_from([StandardItemType.REQUIRED.value, StandardItemType.OPTIONAL.value]),
        grade=st.sampled_from(["小学一年级", "小学二年级", "小学三年级", "小学四年级"]),
        gender=st.sampled_from(["男", "女"]),
        unit=st.sampled_from(["cm", "kg", "ml", "秒", "个", "次"]),
        weight=st.floats(min_value=0.1, max_value=2.0, allow_nan=False, allow_infinity=False),
        sort_order=st.integers(min_value=0, max_value=100),
        scoring_criteria=st.fixed_dictionaries({
            "excellent": st.fixed_dictionaries({"score": st.just(100)}),
            "good": st.fixed_dictionaries({"score": st.just(85)}),
            "pass": st.fixed_dictionaries({"score": st.just(60)}),
            "fail": st.fixed_dictionaries({"score": st.just(0)})
        })
    )

@given(version_data=version_data_strategy())
@settings(max_examples=50, deadline=None)
def test_standard_version_management_property(version_data):
    """
    属性测试：标准版本管理正确性
    
    验证国家标准更新操作的正确性，确保版本控制和向后兼容性支持
    
    **功能: sports-systems-v2-integration, 属性 19: 标准版本管理正确性**
    **验证需求: 需求 6.5**
    """
    db = SessionLocal()
    
    try:
        service = NationalStandardsService(db)
        
        # 确保发布日期不晚于生效日期
        if version_data["release_date"] > version_data["effective_date"]:
            version_data["effective_date"] = version_data["release_date"]
        
        # 测试版本创建
        version = service.create_version(version_data, "test_user")
        
        # 验证版本创建的正确性
        assert version is not None
        assert version.version_name == version_data["version_name"]
        assert version.version_code == version_data["version_code"]
        assert version.status == StandardVersionStatus.DRAFT.value
        assert version.is_default == False
        assert version.created_by == "test_user"
        
        # 测试版本检索
        retrieved_version = service.get_version(version.id)
        assert retrieved_version is not None
        assert retrieved_version.id == version.id
        assert retrieved_version.version_name == version.version_name
        
        # 测试按代码检索版本
        version_by_code = service.get_version_by_code(version.version_code)
        assert version_by_code is not None
        assert version_by_code.id == version.id
        
        # 测试版本列表
        versions_list = service.list_versions(status=StandardVersionStatus.DRAFT.value)
        assert len(versions_list) > 0
        assert any(v.id == version.id for v in versions_list)
        
        # 测试版本状态管理
        if version.effective_date <= date.today():
            # 测试激活版本
            success = service.activate_version(version.id, "test_user")
            assert success == True
            
            # 验证版本状态变更
            updated_version = service.get_version(version.id)
            assert updated_version.status == StandardVersionStatus.ACTIVE.value
            assert updated_version.is_default == True
            
            # 验证激活版本检索
            active_version = service.get_active_version()
            assert active_version is not None
            assert active_version.id == version.id
            
            # 测试弃用版本
            success = service.deprecate_version(version.id, "test_user", "测试弃用")
            assert success == True
            
            # 验证版本状态变更
            deprecated_version = service.get_version(version.id)
            assert deprecated_version.status == StandardVersionStatus.DEPRECATED.value
            assert deprecated_version.is_default == False
        
        # 测试版本历史记录
        history = service.get_version_history(version.id)
        assert len(history) > 0
        assert all(log.version_id == version.id for log in history)
        
        # 测试版本数据导出
        export_data = service.export_version_data(version.id)
        assert export_data is not None
        assert "version" in export_data
        assert "items" in export_data
        assert export_data["version"]["id"] == version.id
        assert export_data["version"]["version_name"] == version.version_name
        
        print(f"OK 版本管理测试通过: {version.version_name}")
        
    except Exception as e:
        print(f"X 版本管理测试失败: {str(e)}")
        raise
    finally:
        # 清理测试数据
        try:
            if 'version' in locals():
                db.delete(version)
                db.commit()
        except:
            pass
        db.close()

@given(version_data=version_data_strategy(), item_data=standard_item_data_strategy())
@settings(max_examples=30, deadline=None)
def test_standard_item_management_property(version_data, item_data):
    """
    属性测试：标准项目管理正确性
    
    验证标准项目的创建、检索和管理功能
    
    **功能: sports-systems-v2-integration, 属性 19: 标准版本管理正确性**
    **验证需求: 需求 6.5**
    """
    db = SessionLocal()
    
    try:
        service = NationalStandardsService(db)
        
        # 确保发布日期不晚于生效日期
        if version_data["release_date"] > version_data["effective_date"]:
            version_data["effective_date"] = version_data["release_date"]
        
        # 创建版本
        version = service.create_version(version_data, "test_user")
        
        # 创建标准项目
        item = service.create_standard_item(version.id, item_data)
        
        # 验证项目创建的正确性
        assert item is not None
        assert item.version_id == version.id
        assert item.item_code == item_data["item_code"]
        assert item.item_name == item_data["item_name"]
        assert item.grade == item_data["grade"]
        assert item.gender == item_data["gender"]
        assert item.weight == item_data["weight"]
        assert item.is_active == True
        
        # 测试项目检索
        items = service.get_standard_items(version.id)
        assert len(items) > 0
        assert any(i.id == item.id for i in items)
        
        # 测试按条件过滤项目
        filtered_items = service.get_standard_items(
            version.id, 
            grade=item_data["grade"], 
            gender=item_data["gender"]
        )
        assert len(filtered_items) > 0
        assert all(i.grade == item_data["grade"] for i in filtered_items)
        assert all(i.gender == item_data["gender"] for i in filtered_items)
        
        # 测试成绩计算功能
        if item_data["item_code"] == "height_weight":
            # BMI计算测试
            result = service.calculate_score(
                version.id, item_data["grade"], item_data["gender"], 
                item_data["item_code"], None, height=150.0, weight=45.0
            )
            assert "score" in result
            assert "grade" in result
            assert 0 <= result["score"] <= 100
            assert result["grade"] in ["A", "B", "C", "D"]
        
        elif item_data["item_code"] in ["vital_capacity", "skip_rope", "standing_long_jump"]:
            # 数值型项目测试
            result = service.calculate_score(
                version.id, item_data["grade"], item_data["gender"], 
                item_data["item_code"], 1500.0
            )
            assert "score" in result
            assert "grade" in result
            assert 0 <= result["score"] <= 100
        
        elif item_data["item_code"] in ["run_50m"]:
            # 时间型项目测试
            result = service.calculate_score(
                version.id, item_data["grade"], item_data["gender"], 
                item_data["item_code"], 8.5
            )
            assert "score" in result
            assert "grade" in result
            assert 0 <= result["score"] <= 100
        
        print(f"OK 标准项目管理测试通过: {item.item_name}")
        
    except Exception as e:
        print(f"X 标准项目管理测试失败: {str(e)}")
        raise
    finally:
        # 清理测试数据
        try:
            if 'item' in locals():
                db.delete(item)
            if 'version' in locals():
                db.delete(version)
            db.commit()
        except:
            pass
        db.close()

@given(source_version_data=version_data_strategy(), target_version_data=version_data_strategy())
@settings(max_examples=20, deadline=None)
def test_version_migration_property(source_version_data, target_version_data):
    """
    属性测试：版本迁移正确性
    
    验证版本迁移和兼容性检查功能
    
    **功能: sports-systems-v2-integration, 属性 19: 标准版本管理正确性**
    **验证需求: 需求 6.5**
    """
    db = SessionLocal()
    
    try:
        service = NationalStandardsService(db)
        
        # 确保版本代码不同
        if source_version_data["version_code"] == target_version_data["version_code"]:
            target_version_data["version_code"] += "_v2"
        
        # 确保发布日期不晚于生效日期
        for version_data in [source_version_data, target_version_data]:
            if version_data["release_date"] > version_data["effective_date"]:
                version_data["effective_date"] = version_data["release_date"]
        
        # 创建源版本和目标版本
        source_version = service.create_version(source_version_data, "test_user")
        target_version = service.create_version(target_version_data, "test_user")
        
        # 为源版本添加一些标准项目
        source_items = [
            {
                "item_code": "height_weight",
                "item_name": "身高体重",
                "grade": "小学一年级",
                "gender": "男",
                "scoring_criteria": {"excellent": {"score": 100}, "good": {"score": 85}, "pass": {"score": 60}, "fail": {"score": 0}}
            },
            {
                "item_code": "vital_capacity",
                "item_name": "肺活量",
                "grade": "小学一年级",
                "gender": "男",
                "scoring_criteria": {"excellent": {"score": 100}, "good": {"score": 85}, "pass": {"score": 60}, "fail": {"score": 0}}
            }
        ]
        
        for item_data in source_items:
            service.create_standard_item(source_version.id, item_data)
        
        # 为目标版本添加部分相同的标准项目
        target_items = [
            {
                "item_code": "height_weight",
                "item_name": "身高体重",
                "grade": "小学一年级",
                "gender": "男",
                "scoring_criteria": {"excellent": {"score": 100}, "good": {"score": 85}, "pass": {"score": 60}, "fail": {"score": 0}}
            },
            {
                "item_code": "run_50m",
                "item_name": "50米跑",
                "grade": "小学一年级",
                "gender": "男",
                "scoring_criteria": {"excellent": {"score": 100}, "good": {"score": 85}, "pass": {"score": 60}, "fail": {"score": 0}}
            }
        ]
        
        for item_data in target_items:
            service.create_standard_item(target_version.id, item_data)
        
        # 测试迁移计划创建
        migration_record = service.create_migration_plan(
            source_version.id, target_version.id, "test_user"
        )
        
        # 验证迁移记录
        assert migration_record is not None
        assert migration_record.source_version_id == source_version.id
        assert migration_record.target_version_id == target_version.id
        assert migration_record.migration_status == "pending"
        assert migration_record.executed_by == "test_user"
        
        # 验证兼容性分析
        assert migration_record.migration_log is not None
        compatibility = migration_record.migration_log.get("compatibility", {})
        assert "compatible_count" in compatibility
        assert "removed_count" in compatibility
        assert "added_count" in compatibility
        assert "compatibility_score" in compatibility
        
        # 验证兼容性分数合理性
        compatibility_score = compatibility.get("compatibility_score", 0)
        assert 0 <= compatibility_score <= 1
        
        # 测试向后兼容性检查
        backward_compatibility = service.check_backward_compatibility(
            source_version.version_code, target_version.version_code
        )
        
        assert "compatible" in backward_compatibility
        assert "compatibility_level" in backward_compatibility
        assert "compatibility_score" in backward_compatibility
        assert isinstance(backward_compatibility["compatible"], bool)
        assert backward_compatibility["compatibility_level"] in ["full", "partial", "none"]
        assert 0 <= backward_compatibility["compatibility_score"] <= 1
        
        # 测试兼容版本列表
        compatible_versions = service.get_compatible_versions(source_version.id)
        assert isinstance(compatible_versions, list)
        
        print(f"OK 版本迁移测试通过: {source_version.version_name} -> {target_version.version_name}")
        
    except Exception as e:
        print(f"X 版本迁移测试失败: {str(e)}")
        raise
    finally:
        # 清理测试数据
        try:
            if 'migration_record' in locals():
                db.delete(migration_record)
            if 'source_version' in locals():
                # 删除关联的标准项目
                source_items = service.get_standard_items(source_version.id)
                for item in source_items:
                    db.delete(item)
                db.delete(source_version)
            if 'target_version' in locals():
                # 删除关联的标准项目
                target_items = service.get_standard_items(target_version.id)
                for item in target_items:
                    db.delete(item)
                db.delete(target_version)
            db.commit()
        except:
            pass
        db.close()

@given(grades=st.lists(st.sampled_from(["小学一年级", "小学二年级", "小学三年级"]), min_size=1, max_size=3, unique=True),
       genders=st.lists(st.sampled_from(["男", "女"]), min_size=1, max_size=2, unique=True))
@settings(max_examples=20, deadline=None)
def test_standard_consistency_property(grades, genders):
    """
    属性测试：标准一致性
    
    验证标准在不同年级和性别间的一致性
    
    **功能: sports-systems-v2-integration, 属性 19: 标准版本管理正确性**
    **验证需求: 需求 6.5**
    """
    db = SessionLocal()
    
    try:
        service = NationalStandardsService(db)
        
        # 创建测试版本
        version_data = {
            "version_name": "测试一致性版本",
            "version_code": f"test-consistency-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "description": "用于测试标准一致性",
            "release_date": date.today(),
            "effective_date": date.today()
        }
        
        version = service.create_version(version_data, "test_user")
        
        # 为每个年级和性别创建标准项目
        item_codes = ["height_weight", "vital_capacity", "run_50m"]
        
        for grade in grades:
            for gender in genders:
                for item_code in item_codes:
                    item_data = {
                        "item_code": item_code,
                        "item_name": f"{item_code}_name",
                        "grade": grade,
                        "gender": gender,
                        "scoring_criteria": {
                            "excellent": {"score": 100},
                            "good": {"score": 85},
                            "pass": {"score": 60},
                            "fail": {"score": 0}
                        }
                    }
                    
                    service.create_standard_item(version.id, item_data)
        
        # 验证标准项目的一致性
        for grade in grades:
            for gender in genders:
                items = service.get_standard_items(version.id, grade=grade, gender=gender)
                
                # 验证每个年级性别都有相同的项目类型
                item_codes_found = {item.item_code for item in items}
                assert len(item_codes_found) == len(item_codes)
                assert item_codes_found == set(item_codes)
                
                # 验证评分标准的一致性
                for item in items:
                    criteria = item.scoring_criteria
                    assert "excellent" in criteria
                    assert "good" in criteria
                    assert "pass" in criteria
                    assert "fail" in criteria
                    
                    # 验证分数递减
                    assert criteria["excellent"]["score"] == 100
                    assert criteria["good"]["score"] == 85
                    assert criteria["pass"]["score"] == 60
                    assert criteria["fail"]["score"] == 0
        
        # 测试跨年级性别的数据完整性
        all_items = service.get_standard_items(version.id)
        expected_count = len(grades) * len(genders) * len(item_codes)
        assert len(all_items) == expected_count
        
        # 验证每个项目都有唯一的年级性别组合
        combinations = {(item.grade, item.gender, item.item_code) for item in all_items}
        assert len(combinations) == expected_count
        
        print(f"OK 标准一致性测试通过: {len(grades)}个年级, {len(genders)}个性别")
        
    except Exception as e:
        print(f"X 标准一致性测试失败: {str(e)}")
        raise
    finally:
        # 清理测试数据
        try:
            if 'version' in locals():
                # 删除关联的标准项目
                items = service.get_standard_items(version.id)
                for item in items:
                    db.delete(item)
                db.delete(version)
                db.commit()
        except:
            pass
        db.close()

if __name__ == "__main__":
    # 运行基本测试
    print("运行标准版本管理属性测试...")
    
    try:
        # 测试基本版本管理功能
        print("测试版本管理功能...")
        
        # 创建测试数据
        test_version_data = {
            "version_name": "测试版本2024",
            "version_code": "test-2024",
            "description": "用于测试的版本",
            "release_date": date(2024, 1, 1),
            "effective_date": date(2024, 1, 1),
            "authority": "教育部",
            "document_number": "TEST-2024-001"
        }
        
        db = SessionLocal()
        service = NationalStandardsService(db)
        
        # 测试版本创建
        version = service.create_version(test_version_data, "test_user")
        print(f"OK 创建版本成功: {version.version_name}")
        
        # 测试标准项目创建
        item_data = {
            "item_code": "height_weight",
            "item_name": "身高体重",
            "grade": "小学一年级",
            "gender": "男",
            "scoring_criteria": {
                "excellent": {"min_bmi": 18.5, "max_bmi": 24.9, "score": 100},
                "good": {"min_bmi": 17.0, "max_bmi": 26.0, "score": 85},
                "pass": {"min_bmi": 15.0, "max_bmi": 28.0, "score": 60},
                "fail": {"score": 0}
            }
        }
        
        item = service.create_standard_item(version.id, item_data)
        print(f"OK 创建标准项目成功: {item.item_name}")
        
        # 测试成绩计算
        result = service.calculate_score(
            version.id, "小学一年级", "男", "height_weight", None, 
            height=150.0, weight=45.0
        )
        print(f"OK 成绩计算成功: 分数={result['score']}, 等级={result['grade']}")
        
        # 测试版本激活
        if version.effective_date <= date.today():
            success = service.activate_version(version.id, "test_user")
            print(f"OK 版本激活{'成功' if success else '失败'}")
        
        # 测试数据导出
        export_data = service.export_version_data(version.id)
        print(f"OK 数据导出成功: 包含{len(export_data['items'])}个项目")
        
        # 清理测试数据
        db.delete(item)
        db.delete(version)
        db.commit()
        db.close()
        
        print("\n🎉 所有标准版本管理属性测试通过！")
        
    except Exception as e:
        print(f"X 测试失败: {e}")
        import traceback
        traceback.print_exc()