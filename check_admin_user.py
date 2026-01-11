#!/usr/bin/env python3
"""
检查管理员用户状态
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent / "backend"
sys.path.insert(0, str(project_root))

from database import SessionLocal
from models import User
from auth import AuthService
import hashlib

def check_admin_user():
    """检查管理员用户"""
    db = SessionLocal()
    try:
        # 查找admin用户
        admin_user = db.query(User).filter(User.username == "admin").first()
        
        if not admin_user:
            print("❌ 管理员用户不存在")
            return
        
        print("✅ 找到管理员用户:")
        print(f"ID: {admin_user.id}")
        print(f"用户名: {admin_user.username}")
        print(f"邮箱: {admin_user.email}")
        print(f"真实姓名: {admin_user.real_name}")
        print(f"角色: {admin_user.role}")
        print(f"状态: {admin_user.status}")
        print(f"密码哈希: {admin_user.hashed_password[:20]}...")
        
        # 测试密码验证
        test_password = "admin123"
        print(f"\n🧪 测试密码验证 (密码: {test_password})")
        
        # 使用SHA256验证
        simple_hash = hashlib.sha256(test_password.encode()).hexdigest()
        if simple_hash == admin_user.hashed_password:
            print("✅ SHA256密码验证成功")
        else:
            print("❌ SHA256密码验证失败")
            print(f"期望: {simple_hash}")
            print(f"实际: {admin_user.hashed_password}")
        
        # 使用AuthService验证
        try:
            if AuthService.verify_password(test_password, admin_user.hashed_password):
                print("✅ AuthService密码验证成功")
            else:
                print("❌ AuthService密码验证失败")
        except Exception as e:
            print(f"❌ AuthService验证出错: {e}")
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_admin_user()