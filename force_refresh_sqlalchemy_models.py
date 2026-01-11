#!/usr/bin/env python3
"""
强制刷新SQLAlchemy模型缓存
"""

import os
import sys
import shutil
import glob

def clear_python_cache():
    """清理Python缓存文件"""
    
    print("🧹 清理Python缓存文件...")
    
    # 清理__pycache__目录
    pycache_dirs = []
    for root, dirs, files in os.walk('.'):
        for dir_name in dirs:
            if dir_name == '__pycache__':
                pycache_dirs.append(os.path.join(root, dir_name))
    
    for pycache_dir in pycache_dirs:
        try:
            shutil.rmtree(pycache_dir)
            print(f"  ✅ 删除: {pycache_dir}")
        except Exception as e:
            print(f"  ⚠️  无法删除 {pycache_dir}: {e}")
    
    # 清理.pyc文件
    pyc_files = glob.glob('**/*.pyc', recursive=True)
    for pyc_file in pyc_files:
        try:
            os.remove(pyc_file)
            print(f"  ✅ 删除: {pyc_file}")
        except Exception as e:
            print(f"  ⚠️  无法删除 {pyc_file}: {e}")
    
    print(f"🎯 清理完成: 删除了 {len(pycache_dirs)} 个缓存目录和 {len(pyc_files)} 个.pyc文件")

def test_model_import():
    """测试模型导入"""
    
    print("🧪 测试SQLAlchemy模型导入...")
    
    try:
        # 切换到backend目录
        original_cwd = os.getcwd()
        if os.path.exists('backend'):
            os.chdir('backend')
        
        # 导入模型
        sys.path.insert(0, '.')
        
        from models import Class
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        
        print("  ✅ 模型导入成功")
        
        # 检查模型字段
        print("📋 Class模型字段:")
        for column in Class.__table__.columns:
            print(f"  - {column.name}: {column.type}")
        
        # 检查sports_teacher_name字段
        if hasattr(Class, 'sports_teacher_name'):
            print("  ✅ sports_teacher_name字段存在于模型中")
        else:
            print("  ❌ sports_teacher_name字段不存在于模型中")
            return False
        
        # 测试数据库连接和查询
        engine = create_engine('sqlite:///sports_teaching.db')
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # 测试查询
        classes = session.query(Class).limit(3).all()
        
        print("📊 测试查询结果:")
        for cls in classes:
            sports_teacher = getattr(cls, 'sports_teacher_name', '字段不存在')
            print(f"  - {cls.class_name}: 体育教师 = {sports_teacher}")
        
        session.close()
        
        print("  ✅ 数据库查询测试成功")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ 模型导入失败: {e}")
        return False
    
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False
    
    finally:
        os.chdir(original_cwd)

def restart_backend_suggestion():
    """提供重启后端的建议"""
    
    print("🔄 重启后端服务建议:")
    print("  方法1: 使用批处理脚本")
    print("    - 运行 restart_backend.bat")
    print("    - 或使用主菜单选择 [4] 重启后端服务")
    print()
    print("  方法2: 手动重启")
    print("    - 停止当前后端进程 (Ctrl+C)")
    print("    - 重新运行 start_backend.bat")
    print()
    print("  方法3: 强制终止并重启")
    print("    - 运行 stop_all.bat")
    print("    - 运行 start_backend.bat")

def main():
    """主函数"""
    
    print("=" * 60)
    print("🔄 强制刷新SQLAlchemy模型缓存")
    print("=" * 60)
    
    # 步骤1: 清理Python缓存
    clear_python_cache()
    
    print()
    
    # 步骤2: 测试模型导入
    if test_model_import():
        print("✅ SQLAlchemy模型测试通过")
    else:
        print("❌ SQLAlchemy模型测试失败")
        print("💡 可能需要检查模型定义或数据库连接")
    
    print()
    
    # 步骤3: 提供重启建议
    restart_backend_suggestion()
    
    print("=" * 60)
    print("✅ 缓存清理完成!")
    print("🚀 请重启后端服务以应用更改")
    print("=" * 60)

if __name__ == "__main__":
    main()