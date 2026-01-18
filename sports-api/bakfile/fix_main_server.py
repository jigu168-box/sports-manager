#!/usr/bin/env python3
"""
修复主服务器的脚本
"""

import os
import sys
from pathlib import Path

def check_syntax():
    """检查主服务器文件的语法"""
    print("🔍 检查主服务器语法...")
    
    try:
        import ast
        with open('simple_fastapi.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 尝试解析AST
        ast.parse(content)
        print("✅ 语法检查通过")
        return True
    except SyntaxError as e:
        print(f"❌ 语法错误: {e}")
        print(f"   行号: {e.lineno}")
        print(f"   位置: {e.offset}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {e}")
        return False

def check_imports():
    """检查关键导入"""
    print("🔍 检查关键导入...")
    
    # 添加路径
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    sys.path.insert(0, str(project_root.parent))
    
    try:
        # 测试基础导入
        from fastapi import FastAPI
        print("✅ FastAPI导入成功")
        
        from config import settings
        print("✅ 配置导入成功")
        
        from database import get_db
        print("✅ 数据库导入成功")
        
        from models import User, Student
        print("✅ 模型导入成功")
        
        # 测试学年服务导入
        from academic_year_service_simple import AcademicYearService
        print("✅ 学年服务导入成功")
        
        return True
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return False

def test_minimal_app():
    """测试最小化应用"""
    print("🔍 测试最小化应用创建...")
    
    try:
        from fastapi import FastAPI
        app = FastAPI(title="测试应用")
        
        @app.get("/test")
        async def test():
            return {"status": "ok"}
        
        print("✅ 最小化应用创建成功")
        return True
    except Exception as e:
        print(f"❌ 应用创建失败: {e}")
        return False

def main():
    print("🚀 主服务器修复诊断")
    print("=" * 50)
    
    os.chdir(Path(__file__).parent)
    
    success = True
    
    if not check_syntax():
        success = False
    
    if not check_imports():
        success = False
    
    if not test_minimal_app():
        success = False
    
    print("=" * 50)
    if success:
        print("✅ 所有检查通过，主服务器应该可以启动")
    else:
        print("❌ 发现问题，需要修复")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)