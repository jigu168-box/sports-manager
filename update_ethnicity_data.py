#!/usr/bin/env python3
"""
直接更新数据库中的民族字段
将空值或代码转换为中文
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

def update_ethnicity_in_database():
    """直接更新数据库中的民族字段"""
    try:
        from sqlalchemy.orm import Session
        from database import SessionLocal, engine
        from models import Student
        
        print("🔧 开始更新数据库中的民族字段...")
        
        db = SessionLocal()
        try:
            # 查询所有学生
            students = db.query(Student).all()
            print(f"📊 找到 {len(students)} 个学生记录")
            
            updated_count = 0
            
            for student in students:
                original_ethnicity = student.ethnicity
                new_ethnicity = None
                
                # 处理空值
                if not original_ethnicity or original_ethnicity in ['null', 'none', '']:
                    new_ethnicity = '汉族'
                # 处理代码
                elif original_ethnicity == '01':
                    new_ethnicity = '汉族'
                elif original_ethnicity == '02':
                    new_ethnicity = '蒙古族'
                elif original_ethnicity == '03':
                    new_ethnicity = '回族'
                elif original_ethnicity.lower() == 'han':
                    new_ethnicity = '汉族'
                # 如果已经是中文，保持不变
                elif any('\u4e00' <= char <= '\u9fff' for char in str(original_ethnicity)):
                    new_ethnicity = original_ethnicity
                else:
                    # 其他未知代码，默认为汉族
                    new_ethnicity = '汉族'
                
                # 更新数据库
                if new_ethnicity and new_ethnicity != original_ethnicity:
                    print(f"  更新学生 {student.real_name}: '{original_ethnicity}' -> '{new_ethnicity}'")
                    student.ethnicity = new_ethnicity
                    updated_count += 1
                else:
                    print(f"  保持学生 {student.real_name}: '{original_ethnicity}' (无需更新)")
            
            if updated_count > 0:
                db.commit()
                print(f"✅ 成功更新了 {updated_count} 个学生的民族字段")
            else:
                print(f"ℹ️  所有学生的民族字段都已正确")
            
            # 验证更新结果
            print(f"\n🔍 验证更新结果:")
            students = db.query(Student).all()
            for student in students:
                print(f"  {student.real_name}: '{student.ethnicity}'")
            
        except Exception as e:
            db.rollback()
            print(f"❌ 更新失败: {e}")
            raise
        finally:
            db.close()
            
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        print("请确保在正确的环境中运行")
    except Exception as e:
        print(f"❌ 执行失败: {e}")

if __name__ == "__main__":
    update_ethnicity_in_database()