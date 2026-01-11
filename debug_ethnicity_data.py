#!/usr/bin/env python3
"""
调试民族字段数据
检查数据库中的实际民族数据
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

def convert_ethnicity_to_chinese(ethnicity_code: str) -> str:
    """将民族代码转换为中文名称"""
    print(f"🔍 转换输入: '{ethnicity_code}' (类型: {type(ethnicity_code)})")
    
    if not ethnicity_code:
        print(f"  -> 空值，返回默认: '汉族'")
        return "汉族"
    
    # 如果已经是中文，直接返回
    if all('\u4e00' <= char <= '\u9fff' for char in ethnicity_code if char.strip()):
        print(f"  -> 已经是中文，直接返回: '{ethnicity_code}'")
        return ethnicity_code
    
    # 民族代码映射表
    ethnicity_map = {
        '01': '汉族', '02': '蒙古族', '03': '回族', '04': '藏族', '05': '维吾尔族',
        '06': '苗族', '07': '彝族', '08': '壮族', '09': '布依族', '10': '朝鲜族',
        '11': '满族', '12': '侗族', '13': '瑶族', '14': '白族', '15': '土家族',
        '16': '哈尼族', '17': '哈萨克族', '18': '傣族', '19': '黎族', '20': '傈僳族',
        '21': '佤族', '22': '畲族', '23': '高山族', '24': '拉祜族', '25': '水族',
        '26': '东乡族', '27': '纳西族', '28': '景颇族', '29': '柯尔克孜族', '30': '土族',
        '31': '达斡尔族', '32': '仫佬族', '33': '羌族', '34': '布朗族', '35': '撒拉族',
        '36': '毛南族', '37': '仡佬族', '38': '锡伯族', '39': '阿昌族', '40': '普米族',
        '41': '塔吉克族', '42': '怒族', '43': '乌孜别克族', '44': '俄罗斯族', '45': '鄂温克族',
        '46': '德昂族', '47': '保安族', '48': '裕固族', '49': '京族', '50': '塔塔尔族',
        '51': '独龙族', '52': '鄂伦春族', '53': '赫哲族', '54': '门巴族', '55': '珞巴族',
        '56': '基诺族',
        # 英文代码
        'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'tibetan': '藏族',
        'uygur': '维吾尔族', 'miao': '苗族', 'yi': '彝族', 'zhuang': '壮族',
        # 其他可能的值
        'null': '汉族', 'none': '汉族', '': '汉族'
    }
    
    # 转换为小写进行匹配
    code_lower = str(ethnicity_code).lower().strip()
    print(f"  -> 转换为小写: '{code_lower}'")
    
    result = ethnicity_map.get(code_lower, ethnicity_code if ethnicity_code else '汉族')
    print(f"  -> 映射结果: '{result}'")
    
    return result

def debug_ethnicity():
    """调试民族数据"""
    print("=" * 60)
    print("🔍 民族字段调试工具")
    print("=" * 60)
    
    # 测试转换函数
    print("\n📋 测试转换函数:")
    test_cases = [
        None,
        "",
        "01",
        "汉族",
        "han",
        "HAN",
        "null",
        "unknown"
    ]
    
    for case in test_cases:
        print(f"\n测试用例: {case}")
        result = convert_ethnicity_to_chinese(case)
        print(f"最终结果: '{result}'")
        print("-" * 30)
    
    # 尝试连接数据库检查实际数据
    try:
        from sqlalchemy.orm import Session
        from database import SessionLocal
        from models import Student
        
        print(f"\n📊 检查数据库中的实际数据:")
        db = SessionLocal()
        
        try:
            students = db.query(Student).limit(10).all()
            print(f"找到 {len(students)} 个学生记录:")
            
            for i, student in enumerate(students, 1):
                ethnicity_raw = student.ethnicity
                ethnicity_converted = convert_ethnicity_to_chinese(ethnicity_raw)
                
                print(f"\n学生 {i}: {student.real_name}")
                print(f"  原始民族数据: '{ethnicity_raw}' (类型: {type(ethnicity_raw)})")
                print(f"  转换后结果: '{ethnicity_converted}'")
                
                # 检查是否为None
                if ethnicity_raw is None:
                    print(f"  ⚠️  民族字段为None")
                elif ethnicity_raw == "":
                    print(f"  ⚠️  民族字段为空字符串")
                else:
                    print(f"  ✅ 民族字段有值")
        
        finally:
            db.close()
            
    except ImportError as e:
        print(f"❌ 无法导入数据库模块: {e}")
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")

if __name__ == "__main__":
    debug_ethnicity()