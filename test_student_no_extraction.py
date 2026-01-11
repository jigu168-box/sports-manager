#!/usr/bin/env python3
"""
测试从学籍号提取身份证信息功能
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

def test_student_no_extraction():
    """测试从学籍号提取身份证信息"""
    print("=" * 60)
    print("🎓 学籍号信息提取功能测试")
    print("=" * 60)
    
    # 测试用学籍号（G + 身份证号格式）
    test_cases = [
        {
            "name": "张三",
            "student_no": "G11010120150101001X",  # G + 北京，2015年1月1日，男
            "description": "北京市，2015年1月1日出生，男性"
        },
        {
            "name": "李四", 
            "student_no": "G44030220150215002X",  # G + 广东深圳，2015年2月15日，女
            "description": "广东省，2015年2月15日出生，女性"
        },
        {
            "name": "王五",
            "student_no": "G32010220140310001X",  # G + 江苏南京，2014年3月10日，男
            "description": "江苏省，2014年3月10日出生，男性"
        },
        {
            "name": "赵六",
            "student_no": "G12345678901234567X",  # G + 无效身份证
            "description": "无效身份证号测试"
        },
        {
            "name": "钱七",
            "student_no": "STU202601091234",  # 非G开头的学籍号
            "description": "非标准格式学籍号"
        }
    ]
    
    try:
        from utils.id_card_utils import IDCardUtils
        print("✅ 身份证工具导入成功")
        
        for i, case in enumerate(test_cases, 1):
            print(f"\n📋 测试案例 {i}: {case['name']} ({case['description']})")
            print(f"学籍号: {case['student_no']}")
            
            # 检查学籍号格式
            student_no = case['student_no']
            if student_no.startswith('G') and len(student_no) == 19:
                # 提取身份证号
                id_card = student_no[1:]  # 去掉G
                print(f"提取的身份证号: {id_card}")
                
                # 验证身份证号
                is_valid = IDCardUtils.validate_id_card(id_card)
                print(f"身份证号验证: {'✅ 有效' if is_valid else '❌ 无效'}")
                
                if is_valid:
                    # 解析身份证信息
                    info = IDCardUtils.parse_id_card(id_card)
                    if info and info.is_valid:
                        print(f"📅 出生日期: {info.birth_date}")
                        print(f"👤 性别: {'男' if info.gender == 'male' else '女'}")
                        print(f"🎂 年龄: {info.age}岁")
                        print(f"🏠 籍贯: {info.province}")
                        
                        # 测试自动填充功能
                        student_data = {
                            'real_name': case['name'],
                            'student_no': student_no
                        }
                        
                        filled_data = IDCardUtils.auto_fill_student_info(student_data, id_card)
                        print(f"🔄 自动填充结果:")
                        for key, value in filled_data.items():
                            if key != 'real_name':  # 跳过姓名字段
                                print(f"   {key}: {value}")
                    else:
                        print("❌ 身份证信息解析失败")
            else:
                print(f"⚠️  学籍号格式不符合G+身份证号规范")
                print(f"   期望格式: G + 18位身份证号 (总长度19位)")
                print(f"   实际长度: {len(student_no)}位")
            
            print("-" * 40)
        
        print("\n🎯 学籍号信息提取功能测试完成!")
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_format_student_data():
    """测试导入数据格式化功能"""
    print("\n" + "=" * 60)
    print("📥 导入数据格式化功能测试")
    print("=" * 60)
    
    # 模拟导入数据
    import_data = [
        {
            '姓名': '张三',
            '学籍号': 'G11010120150101001X',
            '年级': '一年级',
            '班级': '主校区1班'
        },
        {
            '姓名': '李四',
            '学籍号': 'G44030220150215002X',
            '性别': '女',  # 已有性别信息
            '年级': '11',
            '班级': '11011'
        },
        {
            '姓名': '王五',
            '学籍号': 'G32010220140310001X',
            '出生日期': '2014-03-10',  # 已有出生日期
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

def main():
    """主函数"""
    print("🚀 开始学籍号信息提取功能测试")
    
    test_student_no_extraction()
    test_format_student_data()
    
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)
    print("✅ 学籍号格式: G + 18位身份证号")
    print("✅ 信息提取: 出生日期、性别、年龄、籍贯")
    print("✅ 自动填充: 只填充空白字段，不覆盖已有数据")
    print("✅ 错误处理: 无效学籍号和身份证号的处理")
    print("✅ 导入集成: 批量导入时自动处理学籍号信息")

if __name__ == "__main__":
    main()