#!/usr/bin/env python3
"""
简单的classroom字段修复
主要解决SQLAlchemy缓存问题
"""

import sqlite3
import os
import shutil
import glob

def verify_database_structure():
    """验证数据库结构"""
    print("🔍 验证数据库结构...")
    
    try:
        conn = sqlite3.connect("sports_teaching.db")
        cursor = conn.cursor()
        
        # 获取表结构
        cursor.execute("PRAGMA table_info(classes)")
        columns = cursor.fetchall()
        
        print("📋 当前表结构:")
        classroom_exists = False
        for column in columns:
            cid, name, type_, notnull, default_value, pk = column
            print(f"   {name:20s} | {type_:15s}")
            if name == 'classroom':
                classroom_exists = True
        
        if classroom_exists:
            print("✅ classroom字段已存在于数据库中")
        else:
            print("❌ classroom字段不存在，需要添加")
            # 添加字段
            cursor.execute("ALTER TABLE classes ADD COLUMN classroom VARCHAR(100)")
            conn.commit()
            print("✅ classroom字段已添加")
        
        # 测试查询
        cursor.execute("SELECT id, class_name, classroom FROM classes LIMIT 1")
        result = cursor.fetchone()
        if result:
            print(f"✅ 数据库查询测试成功: ID={result[0]}, 班级={result[1]}, 教室={result[2] or 'NULL'}")
        else:
            print("⚠️ 数据库中没有数据")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库验证失败: {e}")
        return False

def clear_python_cache():
    """清理Python缓存"""
    print("\n🧹 清理Python缓存...")
    
    cache_patterns = [
        "backend/__pycache__",
        "backend/**/__pycache__",
        "**/*.pyc",
        "**/*.pyo"
    ]
    
    cleaned_count = 0
    
    for pattern in cache_patterns:
        for path in glob.glob(pattern, recursive=True):
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                    print(f"   删除目录: {path}")
                else:
                    os.remove(path)
                    print(f"   删除文件: {path}")
                cleaned_count += 1
            except Exception as e:
                print(f"   ⚠️ 无法删除 {path}: {e}")
    
    print(f"✅ 清理完成，共处理 {cleaned_count} 个缓存文件/目录")

def create_model_test():
    """创建模型测试脚本"""
    print("\n📝 创建模型测试脚本...")
    
    test_script = '''#!/usr/bin/env python3
"""
测试Class模型是否正常工作
"""

import sys
import os

# 添加backend路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_model():
    try:
        # 导入模型
        from models import Class
        from sqlalchemy import create_engine, text
        from sqlalchemy.orm import sessionmaker
        
        print("✅ 模型导入成功")
        
        # 创建数据库连接
        engine = create_engine('sqlite:///sports_teaching.db', echo=False)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        print("✅ 数据库连接成功")
        
        # 测试原生SQL查询
        result = session.execute(text("SELECT id, class_name, classroom FROM classes LIMIT 1"))
        row = result.fetchone()
        if row:
            print(f"✅ 原生SQL查询成功: {row}")
        
        # 测试ORM查询（不包含classroom字段）
        try:
            class_obj = session.query(Class.id, Class.class_name).first()
            if class_obj:
                print(f"✅ ORM查询成功（不含classroom）: {class_obj}")
        except Exception as e:
            print(f"❌ ORM查询失败: {e}")
        
        # 测试包含classroom字段的查询
        try:
            # 先检查模型是否有classroom属性
            if hasattr(Class, 'classroom'):
                print("✅ Class模型包含classroom属性")
                class_obj = session.query(Class).first()
                if class_obj:
                    print(f"✅ 完整ORM查询成功")
                    print(f"   班级名称: {class_obj.class_name}")
                    print(f"   教室: {getattr(class_obj, 'classroom', 'N/A')}")
            else:
                print("❌ Class模型不包含classroom属性")
        except Exception as e:
            print(f"❌ 包含classroom的查询失败: {e}")
            print("   这通常意味着需要重启后端服务")
        
        session.close()
        return True
        
    except Exception as e:
        print(f"❌ 模型测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🧪 测试Class模型")
    print("=" * 30)
    
    if test_model():
        print("\\n✅ 模型测试完成")
    else:
        print("\\n❌ 模型测试失败")
'''
    
    with open("test_class_model.py", "w", encoding="utf-8") as f:
        f.write(test_script)
    
    print("✅ 测试脚本已创建: test_class_model.py")

def create_restart_guide():
    """创建重启指南"""
    print("\n📋 创建重启指南...")
    
    guide = """# 后端服务重启指南

## 问题说明
SQLAlchemy模型缓存导致无法识别新添加的classroom字段。

## 解决步骤

### 1. 停止后端服务
```bash
# 如果在终端运行，按 Ctrl+C
# 如果是后台服务，找到进程并终止
```

### 2. 清理缓存（已完成）
- Python缓存文件已清理
- __pycache__ 目录已删除

### 3. 重启后端服务
```bash
# 进入backend目录
cd backend

# 重新启动服务
python main.py
# 或者
uvicorn main:app --reload
```

### 4. 验证修复
1. 访问班级管理页面
2. 点击编辑任意班级
3. 确认教室字段可以编辑
4. 保存测试数据

## 如果仍有问题

### 方案1: 强制重新加载模型
```python
# 在Python控制台中执行
import importlib
import sys
if 'models' in sys.modules:
    importlib.reload(sys.modules['models'])
```

### 方案2: 临时移除classroom字段
如果问题持续，可以临时从models.py中注释掉classroom字段：
```python
# classroom = Column(String(100), comment="教室位置")
```

然后重启服务，再取消注释并再次重启。

## 测试命令
```bash
# 运行模型测试
python test_class_model.py
```
"""
    
    with open("RESTART_GUIDE.md", "w", encoding="utf-8") as f:
        f.write(guide)
    
    print("✅ 重启指南已创建: RESTART_GUIDE.md")

def provide_immediate_solution():
    """提供立即解决方案"""
    print("\n🚨 立即解决方案:")
    print("=" * 30)
    
    print("问题原因: SQLAlchemy模型缓存与数据库结构不同步")
    print()
    print("解决步骤:")
    print("1. 🛑 停止后端服务 (Ctrl+C)")
    print("2. 🧹 清理缓存 (已完成)")
    print("3. 🔄 重启后端服务")
    print("4. ✅ 测试班级编辑功能")
    print()
    print("如果重启后仍有问题:")
    print("- 运行: python test_class_model.py")
    print("- 查看: RESTART_GUIDE.md")
    print()
    print("⚠️ 关键: 必须完全重启后端服务，热重载可能不够")

if __name__ == "__main__":
    print("🚀 简单classroom字段修复")
    print("=" * 40)
    
    try:
        # 1. 验证数据库结构
        if not verify_database_structure():
            print("❌ 数据库结构验证失败")
            exit(1)
        
        # 2. 清理Python缓存
        clear_python_cache()
        
        # 3. 创建测试脚本
        create_model_test()
        
        # 4. 创建重启指南
        create_restart_guide()
        
        # 5. 提供立即解决方案
        provide_immediate_solution()
        
        print("\n" + "=" * 40)
        print("✅ 修复准备完成!")
        print("\n🎯 下一步: 重启后端服务")
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        exit(1)