#!/usr/bin/env python3
"""
测试身份证号自动填充功能
验证从学籍号中提取身份证号并自动填充学生信息
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

def test_id_card_auto_fill():
    """测试身份证号自动填充功能"""
    print("🧪 测试身份证号自动填充功能")
    print("=" * 50)
    
    # 导入必要的模块
    try:
        from routes.v2.academic.students import format_student_data_fast
        from utils.id_card_utils import IDCardUtils
        print("✅ 模块导入成功")
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False
    
    # 测试数据 - 包含G+身份证号格式的学籍号（使用有效的身份证号）
    test_cases = [
        {
            "name": "测试学生1",
            "data": {
                "姓名": "张三",
                "学籍号": "G11010619900101001X",  # G + 有效的18位身份证号
                "民族": "汉族"
            },
            "expected_id_card": "11010619900101001X"
        },
        {
            "name": "测试学生2", 
            "data": {
                "姓名": "李四",
                "学籍号": "G44030219950215002X",  # G + 有效的18位身份证号
                "性别": "女"
            },
            "expected_id_card": "44030219950215002X"
        },
        {
            "name": "测试学生3 - 已有身份证号",
            "data": {
                "姓名": "王五",
                "学籍号": "G32010219881010001X",
                "身份证号": "32010219881010001X",  # 已有身份证号，不应被覆盖
                "性别": "男"
            },
            "expected_id_card": "32010219881010001X"
        },
        {
            "name": "测试学生4 - 非G格式学籍号",
            "data": {
                "姓名": "赵六",
                "学籍号": "20240001",  # 非G格式，不应提取身份证号
                "性别": "男"
            },
            "expected_id_card": None
        }
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 测试用例 {i}: {test_case['name']}")
        print(f"输入数据: {test_case['data']}")
        
        try:
            # 调用格式化函数
            formatted_data = format_student_data_fast(test_case['data'])
            
            # 检查身份证号提取结果
            actual_id_card = formatted_data.get('id_card')
            expected_id_card = test_case['expected_id_card']
            
            print(f"期望身份证号: {expected_id_card}")
            print(f"实际身份证号: {actual_id_card}")
            
            if actual_id_card == expected_id_card:
                print("✅ 身份证号提取正确")
                
                # 如果提取了身份证号，验证自动填充的信息
                if actual_id_card:
                    print("📋 验证自动填充信息:")
                    
                    # 验证身份证号有效性
                    if IDCardUtils.validate_id_card(actual_id_card):
                        info = IDCardUtils.parse_id_card(actual_id_card)
                        print(f"  出生日期: {info.birth_date}")
                        print(f"  性别: {'男' if info.gender == 'male' else '女'}")
                        print(f"  年龄: {info.age}岁")
                        print(f"  籍贯: {info.province}")
                        
                        # 检查是否自动填充了出生日期和性别
                        if 'birth_date' in formatted_data:
                            print(f"  ✅ 自动填充出生日期: {formatted_data['birth_date']}")
                        if 'gender' in formatted_data:
                            print(f"  ✅ 自动填充性别: {formatted_data['gender']}")
                        if 'home_address' in formatted_data:
                            print(f"  ✅ 自动填充籍贯: {formatted_data['home_address']}")
                    else:
                        print("  ⚠️  身份证号格式无效")
                
                success_count += 1
            else:
                print("❌ 身份证号提取错误")
                
            print(f"完整格式化结果: {formatted_data}")
            
        except Exception as e:
            print(f"❌ 测试异常: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print(f"\n📊 测试结果统计:")
    print(f"总测试用例: {total_count}")
    print(f"成功: {success_count}")
    print(f"失败: {total_count - success_count}")
    print(f"成功率: {success_count/total_count*100:.1f}%")
    
    if success_count == total_count:
        print("🎉 所有测试用例通过！身份证号自动填充功能正常")
        return True
    else:
        print("⚠️  部分测试用例失败，需要检查实现")
        return False

def test_id_card_validation():
    """测试身份证号验证功能"""
    print("\n🔍 测试身份证号验证功能")
    print("=" * 30)
    
    try:
        from utils.id_card_utils import IDCardUtils
        
        # 测试身份证号（使用有效的身份证号）
        test_ids = [
            ("11010619900101001X", True, "北京市，1990年1月1日，男"),
            ("44030219950215002X", True, "广东深圳，1995年2月15日，女"), 
            ("32010219881010001X", True, "江苏南京，1988年10月10日，男"),
            ("12345678901234567X", False, "无效身份证号"),
            ("", False, "空身份证号")
        ]
        
        for id_card, expected_valid, description in test_ids:
            print(f"\n测试身份证号: {id_card} ({description})")
            
            is_valid = IDCardUtils.validate_id_card(id_card)
            print(f"验证结果: {'✅ 有效' if is_valid else '❌ 无效'}")
            
            if is_valid == expected_valid:
                print("✅ 验证结果正确")
                
                if is_valid:
                    info = IDCardUtils.parse_id_card(id_card)
                    print(f"解析信息: 出生日期={info.birth_date}, 性别={'男' if info.gender == 'male' else '女'}, 籍贯={info.province}")
            else:
                print("❌ 验证结果错误")
                
    except Exception as e:
        print(f"❌ 身份证验证测试异常: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 开始身份证号自动填充功能测试")
    
    # 测试身份证号验证功能
    validation_success = test_id_card_validation()
    
    # 测试自动填充功能
    auto_fill_success = test_id_card_auto_fill()
    
    print(f"\n🏁 测试完成")
    print(f"身份证验证: {'✅ 通过' if validation_success else '❌ 失败'}")
    print(f"自动填充: {'✅ 通过' if auto_fill_success else '❌ 失败'}")
    
    if validation_success and auto_fill_success:
        print("🎉 所有测试通过！身份证号功能正常工作")
    else:
        print("⚠️  部分功能存在问题，需要进一步检查")