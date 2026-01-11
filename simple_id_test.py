#!/usr/bin/env python3
"""
简单的身份证测试
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

try:
    from utils.id_card_utils import IDCardUtils
    print("✅ 身份证工具导入成功")
    
    # 测试身份证号（示例）
    test_id = "11010120150101001X"
    
    # 验证
    is_valid = IDCardUtils.validate_id_card(test_id)
    print(f"身份证号 {test_id} 验证结果: {'有效' if is_valid else '无效'}")
    
    if is_valid:
        # 解析信息
        info = IDCardUtils.parse_id_card(test_id)
        if info and info.is_valid:
            print(f"出生日期: {info.birth_date}")
            print(f"性别: {'男' if info.gender == 'male' else '女'}")
            print(f"年龄: {info.age}岁")
            print(f"籍贯: {info.province}")
            
            # 测试自动填充
            student_data = {'real_name': '张三'}
            filled = IDCardUtils.auto_fill_student_info(student_data, test_id)
            print(f"自动填充结果: {filled}")
    
    print("✅ 身份证功能测试完成")
    
except ImportError as e:
    print(f"❌ 导入失败: {e}")
except Exception as e:
    print(f"❌ 测试失败: {e}")