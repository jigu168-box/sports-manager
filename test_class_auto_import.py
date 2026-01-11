#!/usr/bin/env python3
"""测试班级自动导入功能"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

def test_class_auto_import():
    """测试班级自动导入"""
    from backend.database import SessionLocal
    from backend.utils.class_auto_import import ClassAutoImporter
    
    # 模拟学生数据
    test_students = [
        {
            '姓名': '张三',
            '学籍号': 'G110106201801010001',
            '年级': '一年级',
            '班级': '一年级1班',
            '性别': '男'
        },
        {
            '姓名': '李四',
            '学籍号': 'G110106201801010002',
            '年级': '一年级',
            '班级': '一年级1班',
            '性别': '女'
        },
        {
            '姓名': '王五',
            '学籍号': 'G110106201801010003',
            '年级': '一年级',
            '班级': '一年级2班',
            '性别': '男'
        },
        {
            '姓名': '赵六',
            '学籍号': 'G110106201801010004',
            '年级': '二年级',
            '班级': '二年级1班',
            '性别': '女'
        }
    ]
    
    db = SessionLocal()
    try:
        importer = ClassAutoImporter(db)
        
        print("=== 测试班级自动导入 ===")
        print(f"测试学生数据: {len(test_students)} 个")
        
        # 测试提取班级信息
        class_info_list = importer.extract_class_info_from_students(test_students)
        print(f"\n提取到的班级信息:")
        for class_info in class_info_list:
            print(f"  - {class_info}")
        
        # 测试自动创建班级
        result = importer.process_student_import(test_students)
        print(f"\n班级自动导入结果:")
        print(f"  - 创建: {result['summary']['created_count']} 个")
        print(f"  - 已存在: {result['summary']['existing_count']} 个")
        print(f"  - 失败: {result['summary']['failed_count']} 个")
        
        if result['created']:
            print(f"\n新创建的班级:")
            for cls in result['created']:
                print(f"  - {cls}")
        
        if result['existing']:
            print(f"\n已存在的班级:")
            for cls in result['existing']:
                print(f"  - {cls}")
        
        if result['failed']:
            print(f"\n创建失败的班级:")
            for cls in result['failed']:
                print(f"  - {cls}")
                
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_class_auto_import()