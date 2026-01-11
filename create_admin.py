#!/usr/bin/env python3
"""
手动创建管理员用户
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent / "backend"
sys.path.insert(0, str(project_root))

from database import SessionLocal, engine, Base
from models import User
from auth import AuthService
from datetime import datetime

def create_admin_user():
    """创建管理员用户"""
    # 首先创建数据库表
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表创建完成")
    
    db = SessionLocal()
    try:
        # 检查是否已存在admin用户
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if existing_admin:
            print("✅ 管理员用户已存在")
            return
        
        # 创建新的管理员用户 - 使用简单哈希避免bcrypt问题
        import hashlib
        simple_password = "admin123"
        hashed_password = hashlib.sha256(simple_password.encode()).hexdigest()
        
        admin_user = User(
            username="admin",
            email="admin@school.com",
            real_name="系统管理员",
            hashed_password=hashed_password,
            role="admin",
            status="active",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ 管理员用户创建成功")
        print(f"用户名: {admin_user.username}")
        print(f"邮箱: {admin_user.email}")
        print(f"角色: {admin_user.role}")
        
    except Exception as e:
        print(f"❌ 创建管理员用户失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()