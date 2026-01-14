#!/usr/bin/env python3
"""
测试导入
"""

try:
    print("测试基础导入...")
    from pathlib import Path
    print("✅ pathlib 导入成功")
    
    from sqlalchemy.orm import Session
    print("✅ sqlalchemy 导入成功")
    
    from models import User, Student, Class
    print("✅ models 导入成功")
    
    from schemas import UserCreate, StudentCreate, ClassCreate
    print("✅ schemas 导入成功")
    
    from utils.class_code_utils import ClassCodeUtils
    print("✅ class_code_utils 导入成功")
    
    # 测试班级编码功能
    code = ClassCodeUtils.generate_class_code(1, 1, 1)
    print(f"✅ 生成编码: {code}")
    
    info = ClassCodeUtils.parse_class_code(code)
    print(f"✅ 解析编码: {info.full_name}")
    
    print("🎉 所有导入测试通过!")
    
except ImportError as e:
    print(f"❌ 导入错误: {e}")
except Exception as e:
    print(f"❌ 其他错误: {e}")