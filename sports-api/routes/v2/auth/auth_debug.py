# 体育教学辅助网站 - 认证API路由 v2 (调试版本)
# 纯认证功能：登录、注册、登出、令牌刷新

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import timedelta

from database import get_db
from schemas import (
    UserCreate, UserLogin, UserResponse, UserUpdate,
    TokenResponse, ChangePasswordRequest
)
from crud import user_crud
from auth import AuthService, get_current_user_from_token
from models import UserRoleEnum

# 创建路由器
router = APIRouter()

# 依赖：获取当前用户
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    return get_current_user_from_token(credentials, db)

@router.post("/login", response_model=TokenResponse)
async def login(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录 (调试版本)
    
    输入用户名和密码，返回JWT令牌
    """
    print(f"🔍 V2登录调试 - 收到请求:")
    print(f"   用户名: {user_credentials.username}")
    print(f"   密码: {user_credentials.password}")
    
    try:
        # 查找用户
        print(f"1. 查找用户...")
        user = user_crud.get_user_by_username(db, user_credentials.username)
        if not user:
            print(f"   ❌ 用户不存在")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误 - 用户不存在",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        print(f"   ✅ 找到用户: {user.username} (ID: {user.id})")
        
        # 验证密码
        print(f"2. 验证密码...")
        print(f"   输入密码: {user_credentials.password}")
        print(f"   存储哈希: {user.hashed_password}")
        
        is_password_valid = AuthService.verify_password(user_credentials.password, user.hashed_password)
        print(f"   密码验证结果: {is_password_valid}")
        
        if not is_password_valid:
            print(f"   ❌ 密码验证失败")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误 - 密码不匹配",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        print(f"   ✅ 密码验证成功")
        
        # 检查用户状态
        print(f"3. 检查用户状态...")
        print(f"   用户状态: {user.status}")
        print(f"   状态值: {user.status.value}")
        
        if user.status.value != "active":
            print(f"   ❌ 用户状态不是active")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"用户账户已禁用 - 状态: {user.status.value}",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        print(f"   ✅ 用户状态正常")
        
        # 创建访问令牌
        print(f"4. 创建访问令牌...")
        access_token_expires = timedelta(minutes=30)
        access_token = AuthService.create_access_token(
            data={"sub": str(user.id), "username": user.username},
            expires_delta=access_token_expires
        )
        
        print(f"   ✅ 令牌创建成功: {access_token[:50]}...")
        
        # 构建响应
        print(f"5. 构建响应...")
        try:
            user_response = UserResponse.model_validate(user)
            print(f"   ✅ 用户响应模型创建成功")
            
            token_response = TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=1800,  # 30分钟
                user_info=user_response
            )
            
            print(f"   ✅ 令牌响应模型创建成功")
            print(f"🎉 V2登录成功！")
            
            return token_response
            
        except Exception as model_error:
            print(f"   ❌ 响应模型创建失败: {str(model_error)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"响应构建失败: {str(model_error)}"
            )
        
    except HTTPException as http_error:
        print(f"❌ HTTP异常: {http_error.detail}")
        raise
    except Exception as e:
        print(f"❌ 未知异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录失败: {str(e)}"
        )