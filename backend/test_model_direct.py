#!/usr/bin/env python3
"""
直接测试模型访问
"""

import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from database import SessionLocal
from models import School

def test_school_model():
    """测试School模型"""
    print("🧪 测试School模型直接访问")
    print("=" * 40)
    
    db = SessionLocal()
    try:
        # 1. 查询学校记录
        print("1. 查询学校记录...")
        schools = db.query(School).all()
        print(f"   找到 {len(schools)} 个学校记录")
        
        if schools:
            school = schools[0]
            print(f"   学校ID: {school.id}")
            print(f"   学校名称: {school.school_name}")
            
            # 2. 测试访问school_level字段
            print("\n2. 测试访问school_level字段...")
            try:
                level = school.school_level
                print(f"   ✅ school_level: {level}")
            except Exception as e:
                print(f"   ❌ 访问school_level失败: {e}")
                return False
            
            # 3. 测试更新school_level字段
            print("\n3. 测试更新school_level字段...")
            try:
                original_level = school.school_level
                school.school_level = "middle"
                db.commit()
                print(f"   ✅ 更新成功: {original_level} -> middle")
                
                # 验证更新
                db.refresh(school)
                if school.school_level == "middle":
                    print("   ✅ 验证成功: 字段已更新")
                else:
                    print(f"   ❌ 验证失败: 期望 'middle'，实际 '{school.school_level}'")
                    return False
                    
            except Exception as e:
                print(f"   ❌ 更新school_level失败: {e}")
                return False
            
            # 4. 测试其他扩展字段
            print("\n4. 测试其他扩展字段...")
            try:
                school.principal = "测试校长"
                school.email = "test@school.com"
                school.total_students = 500
                db.commit()
                print("   ✅ 其他字段更新成功")
            except Exception as e:
                print(f"   ❌ 其他字段更新失败: {e}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_school_model()
    if success:
        print("\n🎉 模型测试通过！")
    else:
        print("\n⚠️  模型测试失败！")