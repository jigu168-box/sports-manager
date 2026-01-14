# 体育教学辅助网站 - 用户个人资料API路由 v2
# 个人资料管理：详细信息、头像上传、设置管理

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
import os
import uuid
from typing import Optional

from database import get_db, Base, engine
from schemas import UserResponse
from crud import user_crud
from auth import get_current_user_from_token
from models import User

# 创建路由器
router = APIRouter()

# 依赖：获取当前用户
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    return get_current_user_from_token(credentials, db)

# 用户详细资料模型
class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True)
    real_name = Column(String(100))
    email = Column(String(100))
    phone = Column(String(20))
    id_card = Column(String(18))
    address = Column(Text)
    bio = Column(Text)
    birth_date = Column(String(10))
    gender = Column(String(10))
    avatar_url = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# 用户设置模型
class UserSettings(Base):
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, index=True)
    theme = Column(String(20), default='light')
    language = Column(String(10), default='zh-CN')
    page_size = Column(Integer, default=20)
    table_size = Column(String(10), default='middle')
    email_notifications = Column(Boolean, default=True)
    system_notifications = Column(Boolean, default=True)
    sound_enabled = Column(Boolean, default=True)
    profile_visible = Column(Boolean, default=True)
    activity_visible = Column(Boolean, default=False)
    auto_save = Column(Boolean, default=True)
    confirm_delete = Column(Boolean, default=True)
    show_tips = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# 登录历史模型
class LoginHistory(Base):
    __tablename__ = "login_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    login_time = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    success = Column(Boolean, default=True)

# 创建表
Base.metadata.create_all(bind=engine)

@router.get("/profile")
async def get_user_profile(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取用户详细资料
    """
    try:
        # 查询用户详细资料
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        
        if not profile:
            # 如果没有资料，创建默认资料
            profile = UserProfile(
                user_id=current_user.id,
                real_name=current_user.username,
                email=getattr(current_user, 'email', ''),
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)
        
        return {
            "user_id": profile.user_id,
            "real_name": profile.real_name,
            "email": profile.email,
            "phone": profile.phone,
            "id_card": profile.id_card,
            "address": profile.address,
            "bio": profile.bio,
            "birth_date": profile.birth_date,
            "gender": profile.gender,
            "avatar_url": profile.avatar_url,
            "created_at": profile.created_at,
            "updated_at": profile.updated_at
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户资料失败: {str(e)}"
        )

@router.put("/profile")
async def update_user_profile(
    profile_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新用户详细资料
    """
    try:
        # 查询现有资料
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        
        if not profile:
            # 创建新资料
            profile = UserProfile(user_id=current_user.id)
            db.add(profile)
        
        # 更新字段
        allowed_fields = ['real_name', 'email', 'phone', 'id_card', 'address', 'bio', 'birth_date', 'gender']
        for field in allowed_fields:
            if field in profile_data:
                setattr(profile, field, profile_data[field])
        
        profile.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(profile)
        
        return {
            "message": "用户资料更新成功",
            "profile": {
                "user_id": profile.user_id,
                "real_name": profile.real_name,
                "email": profile.email,
                "phone": profile.phone,
                "id_card": profile.id_card,
                "address": profile.address,
                "bio": profile.bio,
                "birth_date": profile.birth_date,
                "gender": profile.gender,
                "avatar_url": profile.avatar_url,
                "updated_at": profile.updated_at
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新用户资料失败: {str(e)}"
        )

@router.post("/profile/avatar")
async def upload_avatar(
    avatar: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    上传用户头像
    """
    try:
        # 检查文件类型
        if not avatar.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="只能上传图片文件"
            )
        
        # 检查文件大小 (5MB)
        if avatar.size > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="文件大小不能超过5MB"
            )
        
        # 创建上传目录
        upload_dir = "uploads/avatars"
        os.makedirs(upload_dir, exist_ok=True)
        
        # 生成唯一文件名
        file_extension = avatar.filename.split('.')[-1] if '.' in avatar.filename else 'jpg'
        filename = f"{current_user.id}_{uuid.uuid4().hex}.{file_extension}"
        file_path = os.path.join(upload_dir, filename)
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            content = await avatar.read()
            buffer.write(content)
        
        # 更新用户资料中的头像URL
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        if not profile:
            profile = UserProfile(user_id=current_user.id)
            db.add(profile)
        
        # 删除旧头像文件
        if profile.avatar_url:
            old_file_path = profile.avatar_url.replace('/uploads/', 'uploads/')
            if os.path.exists(old_file_path):
                os.remove(old_file_path)
        
        profile.avatar_url = f"/uploads/avatars/{filename}"
        profile.updated_at = datetime.utcnow()
        db.commit()
        
        return {
            "message": "头像上传成功",
            "avatar_url": profile.avatar_url
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"头像上传失败: {str(e)}"
        )

@router.get("/settings")
async def get_user_settings(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取用户设置
    """
    try:
        # 查询用户设置
        settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
        
        if not settings:
            # 如果没有设置，创建默认设置
            settings = UserSettings(user_id=current_user.id)
            db.add(settings)
            db.commit()
            db.refresh(settings)
        
        return {
            "theme": settings.theme,
            "language": settings.language,
            "page_size": settings.page_size,
            "table_size": settings.table_size,
            "email_notifications": settings.email_notifications,
            "system_notifications": settings.system_notifications,
            "sound_enabled": settings.sound_enabled,
            "profile_visible": settings.profile_visible,
            "activity_visible": settings.activity_visible,
            "auto_save": settings.auto_save,
            "confirm_delete": settings.confirm_delete,
            "show_tips": settings.show_tips
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户设置失败: {str(e)}"
        )

@router.put("/settings")
async def update_user_settings(
    settings_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新用户设置
    """
    try:
        # 查询现有设置
        settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
        
        if not settings:
            # 创建新设置
            settings = UserSettings(user_id=current_user.id)
            db.add(settings)
        
        # 更新字段
        allowed_fields = [
            'theme', 'language', 'page_size', 'table_size',
            'email_notifications', 'system_notifications', 'sound_enabled',
            'profile_visible', 'activity_visible', 'auto_save', 'confirm_delete', 'show_tips'
        ]
        for field in allowed_fields:
            if field in settings_data:
                setattr(settings, field, settings_data[field])
        
        settings.updated_at = datetime.utcnow()
        db.commit()
        
        return {"message": "用户设置更新成功"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新用户设置失败: {str(e)}"
        )

@router.get("/login-history")
async def get_login_history(
    page: int = 1,
    limit: int = 20,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取登录历史
    """
    try:
        offset = (page - 1) * limit
        
        # 查询登录历史
        history = db.query(LoginHistory).filter(
            LoginHistory.user_id == current_user.id
        ).order_by(LoginHistory.login_time.desc()).offset(offset).limit(limit).all()
        
        # 统计总数
        total = db.query(LoginHistory).filter(LoginHistory.user_id == current_user.id).count()
        
        return {
            "history": [
                {
                    "id": record.id,
                    "login_time": record.login_time,
                    "ip_address": record.ip_address,
                    "user_agent": record.user_agent,
                    "success": record.success
                }
                for record in history
            ],
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取登录历史失败: {str(e)}"
        )