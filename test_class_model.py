#!/usr/bin/env python3
"""
测试SQLAlchemy模型
"""

import sys
import os
sys.path.append('backend')

def test_class_model():
    """测试Class模型"""
    try:
        from database import get_db
        import models
        
        # 获取数据库会话
        db = next(get_db())
        
        # 查询班级
        classes = db.query(models.Class).limit(3).all()
        
        print("班级查询测试:")
        print("ID | 班级名称 | 班主任 | 副班主任 | 体育教师")
        print("-" * 60)
        
        for cls in classes:
            sports_teacher = getattr(cls, 'sports_teacher_name', '字段不存在')
            print(f"{cls.id:2d} | {cls.class_name:12s} | {cls.class_teacher_name or '未分配':8s} | {cls.assistant_teacher_name or '未分配':8s} | {sports_teacher or '未分配'}")
        
        print("\n✅ 模型测试成功")
        return True
        
    except Exception as e:
        print(f"❌ 模型测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_class_model()
