# 体育教学辅助网站 - 管理员用户管理API路由 v2
# 管理员专用的用户管理功能

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from schemas import (
    UserCreate, UserResponse, UserUpdate, BaseResponse
)
from crud import user_crud
from models import UserRoleEnum, StatusEnum
from auth import get_current_user_from_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# 创建路由器
router = APIRouter()

# 依赖：获取当前用户
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    return get_current_user_from_token(credentials, db)

def require_admin(current_user = Depends(get_current_user)):
    """要求管理员权限"""
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user

@router.get("/", response_model=dict)
async def get_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    role: Optional[UserRoleEnum] = Query(None, description="角色过滤"),
    status: Optional[StatusEnum] = Query(None, description="状态过滤"),
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    获取用户列表（管理员专用）
    
    需要admin角色权限
    """
    try:
        users, total = user_crud.get_users(
            db, 
            skip=(page - 1) * page_size,
            limit=page_size,
            role=role.value if role else None,
            status=status.value if status else None,
            search=search
        )
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "items": [UserResponse.model_validate(user) for user in users]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取用户列表失败: {str(e)}"
        )

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int, 
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    获取用户详细信息（管理员专用）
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

@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(
    user_data: UserCreate, 
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    创建新用户（管理员专用）
    """
    try:
        # 检查用户名是否已存在
        existing_user = user_crud.get_user_by_username(db, user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
        
        # 检查邮箱是否已存在
        if user_data.email:
            existing_email = user_crud.get_user_by_email(db, user_data.email)
            if existing_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="邮箱已被使用"
                )
        
        # 加密密码
        from auth import AuthService
        hashed_password = AuthService.get_password_hash(user_data.password)
        user_data_dict = user_data.dict(exclude={"password"})
        user_data_dict["hashed_password"] = hashed_password
        
        # 创建用户
        new_user = user_crud.create_user(db, user_data_dict)
        
        return UserResponse.model_validate(new_user)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    更新用户信息（管理员专用）
    """
    try:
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

@router.put("/{user_id}/role")
async def update_user_role(
    user_id: int,
    role: UserRoleEnum,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    更新用户角色（管理员专用）
    """
    try:
        # 检查目标用户是否存在
        target_user = user_crud.get_user_by_id(db, user_id)
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 更新用户角色
        updated_user = user_crud.update_user_role(db, user_id, role)
        
        return UserResponse.model_validate(updated_user)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新用户角色失败: {str(e)}"
        )

@router.put("/{user_id}/status")
async def toggle_user_status(
    user_id: int,
    status: StatusEnum,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    切换用户状态（管理员专用）
    """
    try:
        # 检查用户是否存在
        existing_user = user_crud.get_user(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 更新用户状态
        success = user_crud.update_user_status(db, user_id, status)
        if not success:
            raise HTTPException(status_code=500, detail="状态更新失败")
        
        return {"message": f"用户状态已更新为: {status.value}", "user_id": user_id, "status": status.value}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"切换用户状态失败: {str(e)}")

@router.post("/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    password_data: dict,
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    重置用户密码（管理员专用）
    """
    try:
        # 检查用户是否存在
        existing_user = user_crud.get_user(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        new_password = password_data.get("new_password")
        if not new_password:
            raise HTTPException(status_code=400, detail="缺少新密码")
        
        # 加密新密码
        from auth import AuthService
        hashed_password = AuthService.get_password_hash(new_password)
        
        # 更新密码
        success = user_crud.update_user_password(db, user_id, hashed_password)
        if not success:
            raise HTTPException(status_code=500, detail="密码重置失败")
        
        return {"message": "密码重置成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重置密码失败: {str(e)}")

@router.delete("/{user_id}", response_model=BaseResponse)
async def delete_user(
    user_id: int, 
    db: Session = Depends(get_db),
    admin_user = Depends(require_admin)
):
    """
    删除用户（管理员专用）
    """
    try:
        # 检查用户是否存在
        existing_user = user_crud.get_user(db, user_id)
        if not existing_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 不能删除自己
        if user_id == admin_user.id:
            raise HTTPException(status_code=400, detail="不能删除自己的账户")
        
        # 删除用户
        success = user_crud.delete_user(db, user_id)
        if not success:
            raise HTTPException(status_code=500, detail="删除用户失败")
        
        return BaseResponse(message="用户删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除用户失败: {str(e)}")