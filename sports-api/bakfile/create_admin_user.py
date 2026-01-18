#!/usr/bin/env python3
"""
创建管理员用户
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from database import SessionLocal
from models import User, UserRoleEnum, StatusEnum
from auth import AuthService

def create_admin_user():
    """创建管理员用户"""
    db = SessionLocal()
    
    try:
        # 检查是否已存在 admin 用户
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if existing_admin:
            print("管理员用户已存在")
            return
        
        # 创建管理员用户
        hashed_password = AuthService.get_password_hash("admin123")
        
        admin_user = User(
            username="admin",
            email="admin@example.com",
            real_name="系统管理员",
            hashed_password=hashed_password,
            role=UserRoleEnum.admin,
            status=StatusEnum.active
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"管理员用户创建成功:")
        print(f"  用户名: admin")
        print(f"  密码: admin123")
        print(f"  角色: {admin_user.role.value}")
        print(f"  状态: {admin_user.status.value}")
        
    except Exception as e:
        print(f"创建管理员用户失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()