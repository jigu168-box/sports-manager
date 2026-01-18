#!/usr/bin/env python3
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    from sqlalchemy.orm import Session
    from database import SessionLocal
    from crud import user_crud
    from auth import AuthService
    
    print("✓ 所有模块导入成功")
    
    # 测试数据库连接
    db = SessionLocal()
    print("✓ 数据库连接成功")
    
    # 测试用户认证
    user = user_crud.authenticate_user(db, "admin", "admin123")
    if user:
        print(f"✓ 用户认证成功: {user.username} ({user.real_name})")
        
        # 测试JWT令牌创建
        from datetime import timedelta
        access_token = AuthService.create_access_token(
            data={"sub": str(user.id)}, 
            expires_delta=timedelta(minutes=30)
        )
        print(f"✓ JWT令牌创建成功: {access_token[:50]}...")
        
    else:
        print("❌ 用户认证失败")
    
    db.close()
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()