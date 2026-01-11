#!/usr/bin/env python3
"""
强制刷新SQLAlchemy模型映射
"""

import sys
import os
sys.path.append('backend')

def force_refresh_models():
    """强制刷新SQLAlchemy模型"""
    print("=== 强制刷新SQLAlchemy模型 ===")
    
    try:
        # 导入必要的模块
        from sqlalchemy import create_engine, MetaData, inspect
        from database import get_db, engine
        import models
        
        print("1. 检查当前模型定义...")
        
        # 检查Class模型是否有sports_teacher_name属性
        if hasattr(models.Class, 'sports_teacher_name'):
            print("✓ Class模型包含sports_teacher_name字段")
        else:
            print("✗ Class模型缺少sports_teacher_name字段")
            return False
        
        print("2. 检查数据库表结构...")
        
        # 使用inspector检查实际数据库结构
        inspector = inspect(engine)
        columns = inspector.get_columns('classes')
        
        sports_teacher_column = None
        for column in columns:
            if column['name'] == 'sports_teacher_name':
                sports_teacher_column = column
                break
        
        if sports_teacher_column:
            print("✓ 数据库表包含sports_teacher_name字段")
            print(f"  字段类型: {sports_teacher_column['type']}")
            print(f"  可为空: {sports_teacher_column['nullable']}")
        else:
            print("✗ 数据库表缺少sports_teacher_name字段")
            return False
        
        print("3. 刷新模型映射...")
        
        # 清除SQLAlchemy的元数据缓存
        models.Base.metadata.clear()
        
        # 重新反射数据库结构
        models.Base.metadata.reflect(bind=engine)
        
        print("✓ 模型映射已刷新")
        
        print("4. 测试模型查询...")
        
        # 测试查询
        from sqlalchemy.orm import sessionmaker
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        db = SessionLocal()
        try:
            # 尝试查询一个班级
            class_obj = db.query(models.Class).first()
            if class_obj:
                print(f"✓ 查询成功: {class_obj.class_name}")
                print(f"  班主任: {class_obj.class_teacher_name}")
                print(f"  副班主任: {class_obj.assistant_teacher_name}")
                print(f"  体育教师: {getattr(class_obj, 'sports_teacher_name', '字段不可访问')}")
            else:
                print("! 没有找到班级数据")
        finally:
            db.close()
        
        return True
        
    except Exception as e:
        print(f"✗ 刷新失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_model_test_script():
    """创建模型测试脚本"""
    print("\n=== 创建模型测试脚本 ===")
    
    test_script = '''#!/usr/bin/env python3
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
        
        print("\\n✅ 模型测试成功")
        return True
        
    except Exception as e:
        print(f"❌ 模型测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_class_model()
'''
    
    with open('test_class_model.py', 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print("✓ 创建了 test_class_model.py 脚本")

if __name__ == "__main__":
    if force_refresh_models():
        create_model_test_script()
        
        print("\n🎉 SQLAlchemy模型刷新完成！")
        print("\n下一步:")
        print("1. 重启���端服务")
        print("2. 运行测试: python test_class_model.py")
        print("3. 检查前端是否能正常加载数据")
    else:
        print("\n❌ 模型刷新失败，请检查错误信息。")