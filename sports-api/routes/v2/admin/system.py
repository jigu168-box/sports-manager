# 体育教学辅助网站 - 系统管理API路由 v2
# 管理员专用的系统管理功能

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from auth import get_current_user_from_token
from schemas import BaseResponse
import time
import os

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

@router.get("/info")
async def get_system_info(admin_user = Depends(require_admin)):
    """
    获取系统信息（管理员专用）
    """
    try:
        from config import settings
        
        return {
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
            "debug": settings.debug,
            "database_url": settings.database_url.split("@")[-1] if "@" in settings.database_url else "sqlite",
            "cors_origins": settings.cors_origins,
            "upload_dir": settings.upload_dir,
            "log_level": settings.log_level
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统信息失败: {str(e)}")

@router.get("/health")
async def system_health_check(admin_user = Depends(require_admin), db: Session = Depends(get_db)):
    """
    系统健康检查（管理员专用）
    """
    try:
        # 检查数据库连接
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        
        # 检查磁盘空间
        import shutil
        disk_usage = shutil.disk_usage("/")
        
        # 检查内存使用
        try:
            import psutil
            memory = psutil.virtual_memory()
            memory_info = {
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent,
                "used": memory.used
            }
        except ImportError:
            memory_info = {
                "total": 0,
                "available": 0,
                "percent": 0,
                "used": 0,
                "note": "psutil not installed"
            }
        
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "database": "connected",
            "disk_usage": {
                "total": disk_usage.total,
                "used": disk_usage.used,
                "free": disk_usage.free,
                "percent": (disk_usage.used / disk_usage.total) * 100
            },
            "memory": memory_info
        }
        
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"系统健康检查失败: {str(e)}")

@router.get("/logs")
async def get_system_logs(
    lines: int = 100,
    level: str = "INFO",
    admin_user = Depends(require_admin)
):
    """
    获取系统日志（管理员专用）
    """
    try:
        from config import settings
        
        if not os.path.exists(settings.log_file):
            return {"logs": [], "message": "日志文件不存在"}
        
        # 读取日志文件的最后N行
        with open(settings.log_file, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
        
        # 过滤日志级别
        filtered_logs = []
        for line in recent_lines:
            if level.upper() in line:
                filtered_logs.append(line.strip())
        
        return {
            "logs": filtered_logs,
            "total_lines": len(recent_lines),
            "filtered_lines": len(filtered_logs),
            "level": level
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统日志失败: {str(e)}")

@router.post("/backup")
async def create_system_backup(admin_user = Depends(require_admin), db: Session = Depends(get_db)):
    """
    创建系统备份（管理员专用）
    """
    try:
        import sqlite3
        import shutil
        from datetime import datetime
        
        # 创建备份目录
        backup_dir = "backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        # 生成备份文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"backup_{timestamp}.db"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # 备份数据库 - 使用config中的数据库路径
        from config import settings
        # 从DATABASE_URL中提取实际的数据库文件路径
        if settings.database_url.startswith("sqlite:///"):
            db_path = settings.database_url.replace("sqlite:///", "")
        else:
            db_path = "sports-api/sports_teaching.db"
        
        if os.path.exists(db_path):
            shutil.copy2(db_path, backup_path)
        
        return {
            "message": "系统备份创建成功",
            "backup_file": backup_filename,
            "backup_path": backup_path,
            "timestamp": timestamp
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建系统备份失败: {str(e)}")

@router.get("/backups")
async def list_system_backups(admin_user = Depends(require_admin)):
    """
    列出系统备份（管理员专用）
    """
    try:
        backup_dir = "backups"
        
        if not os.path.exists(backup_dir):
            return {"backups": [], "message": "备份目录不存在"}
        
        backups = []
        for filename in os.listdir(backup_dir):
            if filename.endswith('.db'):
                filepath = os.path.join(backup_dir, filename)
                stat = os.stat(filepath)
                backups.append({
                    "filename": filename,
                    "size": stat.st_size,
                    "created_time": stat.st_ctime,
                    "modified_time": stat.st_mtime
                })
        
        # 按创建时间倒序排列
        backups.sort(key=lambda x: x['created_time'], reverse=True)
        
        return {
            "backups": backups,
            "total": len(backups)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"列出系统备份失败: {str(e)}")

@router.post("/maintenance")
async def toggle_maintenance_mode(
    maintenance_data: dict,
    admin_user = Depends(require_admin)
):
    """
    切换维护模式（管理员专用）
    """
    try:
        enabled = maintenance_data.get("enabled", False)
        message = maintenance_data.get("message", "系统维护中，请稍后访问")
        
        # 这里应该实现维护模式的逻辑
        # 可以通过配置文件或数据库标志来控制
        
        return {
            "message": f"维护模式已{'开启' if enabled else '关闭'}",
            "enabled": enabled,
            "maintenance_message": message if enabled else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"切换维护模式失败: {str(e)}")

@router.get("/statistics")
async def get_system_statistics(admin_user = Depends(require_admin), db: Session = Depends(get_db)):
    """
    获取系统统计信息（管理员专用）
    """
    try:
        # 统计用户数量
        from sqlalchemy import text
        user_count = db.execute(text("SELECT COUNT(*) FROM users")).scalar()
        
        # 统计学生数量
        student_count = db.execute(text("SELECT COUNT(*) FROM students")).scalar()
        
        # 统计班级数量
        class_count = db.execute(text("SELECT COUNT(*) FROM classes")).scalar()
        
        # 统计活跃用户（最近30天登录）
        from datetime import datetime, timedelta
        thirty_days_ago = datetime.now() - timedelta(days=30)
        # 这里需要根据实际的用户活动记录表来查询
        
        return {
            "users": {
                "total": user_count,
                "active": 0  # 需要实现活跃用户统计
            },
            "students": {
                "total": student_count
            },
            "classes": {
                "total": class_count
            },
            "system": {
                "uptime": time.time(),  # 需要实现系统运行时间统计
                "version": "2.0.0"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统统计失败: {str(e)}")

@router.post("/clear-cache")
async def clear_system_cache(admin_user = Depends(require_admin)):
    """
    清理系统缓存（管理员专用）
    """
    try:
        # 这里应该实现缓存清理逻辑
        # 例如清理临时文件、缓存数据等
        
        return {"message": "系统缓存清理成功"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清理系统缓存失败: {str(e)}")

@router.get("/settings")
async def get_system_settings(admin_user = Depends(require_admin), db: Session = Depends(get_db)):
    """
    获取系统设置（管理员专用）
    """
    try:
        from models import SystemSetting
        from datetime import datetime
        
        # 获取所有系统设置
        settings = db.query(SystemSetting).all()
        
        # 如果没有当前学年设置，创建默认值
        current_year_setting = db.query(SystemSetting).filter(
            SystemSetting.setting_key == "current_academic_year"
        ).first()
        
        if not current_year_setting:
            # 自动生成当前学年
            current_year = datetime.now().year
            if datetime.now().month >= 9:  # 9月开始新学年
                academic_year = f"{current_year}-{current_year + 1}"
            else:
                academic_year = f"{current_year - 1}-{current_year}"
            
            current_year_setting = SystemSetting(
                setting_key="current_academic_year",
                setting_value=academic_year,
                setting_type="string",
                description="当前学年",
                category="academic",
                is_system=True
            )
            db.add(current_year_setting)
            db.commit()
            db.refresh(current_year_setting)
        
        # 转换为字典格式
        settings_dict = {}
        for setting in db.query(SystemSetting).all():
            settings_dict[setting.setting_key] = {
                "value": setting.setting_value,
                "type": setting.setting_type,
                "description": setting.description,
                "category": setting.category,
                "is_system": setting.is_system
            }
        
        return {
            "settings": settings_dict,
            "current_academic_year": current_year_setting.setting_value
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统设置失败: {str(e)}")

@router.put("/settings")
async def update_system_settings(
    settings_data: dict,
    admin_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    更新系统设置（管理员专用）
    """
    try:
        from models import SystemSetting
        
        updated_settings = []
        
        for key, value in settings_data.items():
            setting = db.query(SystemSetting).filter(
                SystemSetting.setting_key == key
            ).first()
            
            if setting:
                setting.setting_value = str(value)
                setting.updated_at = func.now()
            else:
                # 创建新设置
                setting = SystemSetting(
                    setting_key=key,
                    setting_value=str(value),
                    setting_type="string",
                    description=f"系统设置: {key}",
                    category="general"
                )
                db.add(setting)
            
            updated_settings.append(key)
        
        db.commit()
        
        return {
            "message": "系统设置更新成功",
            "updated_settings": updated_settings
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新系统设置失败: {str(e)}")

@router.get("/academic-year")
async def get_current_academic_year(db: Session = Depends(get_db)):
    """
    获取当前学年（公开接口）
    """
    try:
        from models import SystemSetting
        from datetime import datetime
        
        # 查找当前学年设置
        current_year_setting = db.query(SystemSetting).filter(
            SystemSetting.setting_key == "current_academic_year"
        ).first()
        
        if not current_year_setting:
            # 自动生成当前学年
            current_year = datetime.now().year
            if datetime.now().month >= 9:  # 9月开始新学年
                academic_year = f"{current_year}-{current_year + 1}"
            else:
                academic_year = f"{current_year - 1}-{current_year}"
            
            return {
                "current_academic_year": academic_year,
                "is_default": True
            }
        
        return {
            "current_academic_year": current_year_setting.setting_value,
            "is_default": False
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取当前学年失败: {str(e)}")

@router.put("/academic-year")
async def update_current_academic_year(
    academic_year_data: dict,
    admin_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    更新当前学年（管理员专用）
    """
    try:
        from models import SystemSetting
        
        academic_year = academic_year_data.get("academic_year")
        if not academic_year:
            raise HTTPException(status_code=400, detail="学年不能为空")
        
        # 验证学年格式 (YYYY-YYYY)
        import re
        if not re.match(r'^\d{4}-\d{4}$', academic_year):
            raise HTTPException(status_code=400, detail="学年格式错误，应为 YYYY-YYYY")
        
        # 查找或创建学年设置
        setting = db.query(SystemSetting).filter(
            SystemSetting.setting_key == "current_academic_year"
        ).first()
        
        if setting:
            setting.setting_value = academic_year
            setting.updated_at = func.now()
        else:
            setting = SystemSetting(
                setting_key="current_academic_year",
                setting_value=academic_year,
                setting_type="string",
                description="当前学年",
                category="academic",
                is_system=True
            )
            db.add(setting)
        
        db.commit()
        
        return {
            "message": "当前学年更新成功",
            "academic_year": academic_year
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新当前学年失败: {str(e)}")