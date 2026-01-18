#!/usr/bin/env python3
"""项目错误检测脚本"""
import os
import json
import re

def check_syntax_errors():
    """检查Python语法错误"""
    errors = []
    for root, dirs, files in os.walk('sports-api'):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        compile(f.read(), filepath, 'exec')
                except SyntaxError as e:
                    errors.append(f"{filepath}:{e.lineno} - {e.msg}")
    return errors

def check_port_config():
    """检查端口配置"""
    issues = []
    
    # 检查vite配置
    vite_config = 'sports-web/vite.config.js'
    if os.path.exists(vite_config):
        with open(vite_config, 'r', encoding='utf-8') as f:
            content = f.read()
            match = re.search(r"target:\s*['\"]http://localhost:(\d+)", content)
            if match:
                vite_port = match.group(1)
                issues.append(f"Vite代理端口: {vite_port}")
    
    # 检查main.py端口
    main_py = 'sports-api/main.py'
    if os.path.exists(main_py):
        with open(main_py, 'r', encoding='utf-8') as f:
            content = f.read()
            match = re.search(r'port=(\d+)', content)
            if match:
                backend_port = match.group(1)
                issues.append(f"后端启动端口: {backend_port}")
    
    return issues

def check_env_file():
    """检查环境变量文件"""
    if not os.path.exists('.env'):
        return [".env文件不存在"]
    return []

def main():
    print("=" * 50)
    print("项目错误检测")
    print("=" * 50)
    
    print("\n1. Python语法错误:")
    syntax_errors = check_syntax_errors()
    if syntax_errors:
        for err in syntax_errors:
            print(f"  ❌ {err}")
    else:
        print("  ✅ 无语法错误")
    
    print("\n2. 端口配置:")
    port_issues = check_port_config()
    for issue in port_issues:
        print(f"  ℹ️  {issue}")
    
    print("\n3. 环境变量:")
    env_issues = check_env_file()
    if env_issues:
        for issue in env_issues:
            print(f"  ⚠️  {issue}")
    else:
        print("  ✅ .env文件存在")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
