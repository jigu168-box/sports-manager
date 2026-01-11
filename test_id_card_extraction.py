#!/usr/bin/env python3
"""
测试身份证信息提取功能
"""

import sys
from pathlib import Path

# 添加backend目录到路径
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from utils.id_card_utils import IDCardUtils

def test_id_card_extraction():
    """测试身份证信息提取功能"""
    print("=" * 60)
    print("🆔 身份证信息提取功能测试")
    print("=" * 60)
    
    # 测试用身份证号（示例，非真实）
    test_cases = [
        {
            "name": "张三",
            "id_card": "11010120150101001X",  # 北京，2015年1月1日，男
            "description": "北京市，2015年1月1日出生，男性"
        },
        {
            "name": "李四", 
            "id_card": "44030220150215002X",  # 广东深圳，2015年2月15日，女
            "description": "广东省，2015年2月15日出生，女性"
        },
        {
            "name": "王五",
            "id_card": "32010220140310001X",  # 江苏南京，2014年3月10日，男
            "description": "江苏省，2014年3月10日出生，男性"
        },
        {
            "name": "赵六",
            "id_card": "12345678901234567X",  # 无效身份证
            "description": "无效身份证号测试"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n📋 测试案例 {i}: {case['name']} ({case['description']})")
        print(f"身份证号: {case['id_card']}")
        
        # 验证身份证号
        is_valid = IDCardUtils.validate_id_card(case['id_card'])
        print(f"有效性验证: {'✅ 有效' if is_valid else '❌ 无效'}")
        
        if is_valid:
            # 解析身份证信息
            info = IDCardUtils.parse_id_card(case['id_card'])
            if info and info.is_valid:
                print(f"📅 出生日期: {info.birth_date}")
                print(f"👤 性别: {'男' if info.gender == 'male' else '女'}")
                print(f"🎂 年龄: {info.age}岁")
                print(f"🏠 籍贯: {info.province}")
                
                # 测试自动填充功能
                student_data = {
                    'real_name': case['name'],
                    'id_card': case['id_card']
                }
                
                filled_data = IDCardUtils.auto_fill_student_info(student_data, case['id_card'])
                print(f"🔄 自动填充结果:")
                for key, value in filled_data.items():
                    if key != 'real_name':  # 跳过姓名字段
                        print(f"   {key}: {value}")
            else:
                print("❌ 解析失败")
        
        print("-" * 40)
    
    print("\n🎯 身份证信息提取功能测试完成!")
    print("\n📊 功能说明:")
    print("• 出生日期：从身份证号第7-14位提取（YYYYMMDD格式）")
    print("• 性别：第17位数字，奇数为男性，偶数为女性")
    print("• 年龄：根据出生日期和当前日期计算")
    print("• 籍贯：根据前6位地区代码识别省份")
    print("• 自动填充：只填充空白字段，不覆盖已有数据")

def test_import_integration():
    """测试导入集成功能"""
    print("\n" + "=" * 60)
    print("📥 导入集成功能测试")
    print("=" * 60)
    
    # 模拟导入数据
    import_data = [
        {
            '姓名': '张三',
            '身份证号': '11010120150101001X',
            '年级': '一年级',
            '班级': '主校区1班'
        },
        {
            '姓名': '李四',
            '身份证号': '44030220150215002X',
            '性别': '女',  # 已有性别信息
            '年级': '11',
            '班级': '11011'
        },
        {
            '姓名': '王五',
            '出生日期': '2014-03-10',  # 已有出生日期
            '身份证号': '32010220140310001X',
            '民族': '汉族'
        }
    ]
    
    # 导入backend的格式化函数
    try:
        from simple_fastapi import format_student_data
        
        for i, student_data in enumerate(import_data, 1):
            print(f"\n📋 学生 {i}: {student_data['姓名']}")
            print(f"原始数据: {student_data}")
            
            # 格式化数据
            formatted = format_student_data(student_data)
            print(f"格式化后:")
            for key, value in formatted.items():
                print(f"   {key}: {value}")
            
            print("-" * 40)
            
    except ImportError as e:
        print(f"❌ 无法导入格式化函数: {e}")
        print("请确保在正确的环境中运行此测试")

if __name__ == "__main__":
    test_id_card_extraction()
    test_import_integration()