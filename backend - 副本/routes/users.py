# 体育教学辅助网站 - 用户管理API路由

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from crud import user_crud
from schemas import (
    UserCreate, UserResponse, UserUpdate, BaseResponse
)
from models import UserRoleEnum, StatusEnum
from auth import get_current_user_from_token

# 创建路由器
router = APIRouter(prefix="/api/v1/users", tags=["users"])

# 依赖：获取当前用户
def get_current_user(
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    return get_current_user_from_token(None, db)

@router.get("/", response_model=dict)
async def get_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    role: Optional[UserRoleEnum] = Query(None, description="角色过滤"),
    status: Optional[StatusEnum] = Query(None, description="状态过滤"),
    db: Session = Depends(get_db)
):
    """
    获取用户列表（需要管理员权限）
    """
    try:
        # 这里应该添加权限检查，暂时简化处理
        
        users, total = user_crud.get_users(db, {
            "page": page,
            "page_size": page_size,
            "search": search,
            "role": role,
            "status": status
        })
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "items": [UserResponse.model_validate(user) for user in users]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    获取用户详细信息
    """
    try:
        user = user_crud.get_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        return UserResponse.model_validate(user)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户信息失败: {str(e)}")

@router.get("/me/profile", response_model=UserResponse)
async def get_current_user_profile(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户资料
    """
    try:
        return UserResponse.model_validate(current_user)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户资料失败: {str(e)}")

@router.put("/me/profile", response_model=UserResponse)
async def update_current_user_profile(
    user_data: UserUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新当前用户资料
    """
    try:
        updated_user = user_crud.update_user(db, current_user.id, user_data)
        return UserResponse.model_validate(updated_user)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新用户资料失败: {str(e)}")

@router.put("/me/password", response_model=BaseResponse)
async def change_current_user_password(
    password_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    修改当前用户密码
    """
    try:
        current_password = password_data.get("current_password")
        new_password = password_data.get("new_password")
        
        if not current_password or not new_password:
            raise HTTPException(status_code=400, detail="缺少必要的密码信息")
        
        # 验证当前密码
        from auth import AuthService
        if not AuthService.verify_password(current_password, current_user.hashed_password):
            raise HTTPException(status_code=400, detail="当前密码错误")
        
        # 更新密码
        success = user_crud.update_user_password(db, current_user.id, new_password)
        if not success:
            raise HTTPException(status_code=500, detail="密码更新失败")
        
        return BaseResponse(message="密码修改成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"修改密码失败: {str(e)}")

@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate, 
    db: Session = Depends(get_db)
):
    """
    创建新用户（需要管理员权限）
    """
    try:
        # 这里应该添加权限检查，暂时简化处理
        
        # 加密密码
        from auth import AuthService
        hashed_password = AuthService.get_password_hash(user_data.password)
        user_data_dict = user_data.dict(exclude={"password"})
        user_data_dict["hashed_password"] = hashed_password
        
        # 创建用户
        new_user = user_crud.create_user(db, user_data_dict)
        
        return UserResponse.model_validate(new_user)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):
    """
    更新用户信息（需要管理员权限）
    """
    try:
        # 这里应该添加权限检查，暂时简化处理
        
        # 检查用户是否存在
        existing_user = user_crud.get_user(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 更新用户信息
        updated_user = user_crud.update_user(db, user_id, user_data)
        
        return UserResponse.model_validate(updated_user)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新用户信息失败: {str(e)}")

@router.delete("/{user_id}", response_model=BaseResponse)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    删除用户（需要管理员权限）
    """
    try:
        # 这里应该添加权限检查，暂时简化处理
        
        # 检查用户是否存在
        existing_user = user_crud.get_user(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 删除用户
        success = user_crud.delete_user(db, user_id)
        if not success:
            raise HTTPException(status_code=500, detail="删除用户失败")
        
        return BaseResponse(message="用户删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除用户失败: {str(e)}")