#!/usr/bin/env python3
"""
调试班级自动导入错误
"""

import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_class_importer():
    """测试ClassAutoImporter是否能正常工作"""
    try:
        from database import SessionLocal
        from utils.class_auto_import import ClassAutoImporter
        
        print("=== 测试ClassAutoImporter ===")
        
        # 创建数据库会话
        db = SessionLocal()
        
        # 创建ClassAutoImporter实例
        importer = ClassAutoImporter(db)
        print("✅ ClassAutoImporter实例创建成功")
        
        # 测试数据
        test_students = [
            {
                "姓名": "张三",
                "年级": "一年级",
                "班级": "主校区1班"
            },
            {
                "姓名": "李四",
                "年级": "二年级", 
                "班级": "分校区2班"
            }
        ]
        
        # 测试process_student_import方法
        print("=== 测试process_student_import方法 ===")
        result = importer.process_student_import(test_students)
        print(f"✅ process_student_import执行成功")
        print(f"结果: {result}")
        
        # 检查结果结构
        if 'summary' in result:
            print(f"✅ 结果包含summary字段")
            summary = result['summary']
            if 'created_count' in summary:
                print(f"✅ summary包含created_count字段: {summary['created_count']}")
            else:
                print(f"❌ summary缺少created_count字段")
        else:
            print(f"❌ 结果缺少summary字段")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始调试班级自动导入...")
    success = test_class_importer()
    
    if success:
        print("\n🎉 ClassAutoImporter测试通过！")
    else:
        print("\n❌ ClassAutoImporter测试失败！")
        sys.exit(1)