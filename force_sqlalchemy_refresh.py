#!/usr/bin/env python3
"""
强制刷新SQLAlchemy元数据缓存
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def refresh_sqlalchemy_metadata():
    """刷新SQLAlchemy元数据"""
    print("🔄 强制刷新SQLAlchemy元数据...")
    
    try:
        from sqlalchemy import create_engine, MetaData
        from sqlalchemy.orm import sessionmaker
        from models import Base, Class
        
        # 创建新的引擎
        engine = create_engine('sqlite:///sports_teaching.db', echo=True)
        
        # 清除所有元数据缓存
        print("🧹 清除元数据缓存...")
        Base.metadata.clear()
        
        # 重新反射数据库结构
        print("🔍 重新反射数据库结构...")
        Base.metadata.reflect(bind=engine)
        
        # 重新创建所有表（如果不存在）
        print("🏗️ 确保表结构同步...")
        Base.metadata.create_all(bind=engine)
        
        # 测试Class模型
        print("🧪 测试Class模型...")
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # 检查Class表的列
        inspector = engine.dialect.get_columns(engine.connect(), 'classes')
        print("📋 当前Class表列:")
        for col in inspector:
            print(f"   {col['name']:20s} | {col['type']}")
        
        # 测试查询
        try:
            count = session.query(Class).count()
            print(f"✅ Class模型测试成功，当前记录数: {count}")
        except Exception as e:
            print(f"❌ Class模型测试失败: {e}")
            return False
        
        session.close()
        
        print("✅ SQLAlchemy元数据刷新完成!")
        return True
        
    except Exception as e:
        print(f"❌ 刷新失败: {e}")
        return False

def test_class_operations():
    """测试Class操作"""
    print("\n🧪 测试Class CRUD操作...")
    
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from models import Class
        from datetime import date
        
        engine = create_engine('sqlite:///sports_teaching.db', echo=False)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # 测试创建
        print("📝 测试创建...")
        test_class = Class(
            class_name='SQLAlchemy测试班级',
            class_code='99998',
            grade='测试年级',
            grade_code='99',
            academic_year='2025-2026',
            classroom='SQLAlchemy测试教室',
            max_student_count=50,
            status='active',
            start_date=date.today()
        )
        
        session.add(test_class)
        session.commit()
        test_id = test_class.id
        print(f"✅ 创建成功，ID: {test_id}")
        
        # 测试查询
        print("🔍 测试查询...")
        queried_class = session.query(Class).filter(Class.id == test_id).first()
        if queried_class:
            print(f"✅ 查询成功:")
            print(f"   班级名称: {queried_class.class_name}")
            print(f"   教室: {queried_class.classroom}")
            print(f"   最大学生数: {queried_class.max_student_count}")
        else:
            print("❌ 查询失败")
            return False
        
        # 测试更新
        print("📝 测试更新...")
        queried_class.classroom = 'SQLAlchemy更新教室'
        queried_class.max_student_count = 60
        session.commit()
        
        # 验证更新
        session.refresh(queried_class)
        if (queried_class.classroom == 'SQLAlchemy更新教室' and 
            queried_class.max_student_count == 60):
            print("✅ 更新成功")
        else:
            print("❌ 更新失败")
            return False
        
        # 清理
        session.delete(queried_class)
        session.commit()
        print("🧹 测试数据已清理")
        
        session.close()
        return True
        
    except Exception as e:
        print(f"❌ Class操作测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 强制刷新SQLAlchemy元数据缓存")
    print("=" * 50)
    
    if refresh_sqlalchemy_metadata():
        if test_class_operations():
            print("\n✅ 所有测试通过!")
            print("🎯 SQLAlchemy元数据已成功刷新")
            print("🚀 现在重启后端服务应该可以正常工作")
        else:
            print("\n❌ Class操作测试失败")
    else:
        print("\n❌ 元数据刷新失败")