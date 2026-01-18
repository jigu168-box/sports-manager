#!/usr/bin/env python3
"""
体育教学辅助系统 - 生产就绪FastAPI服务器
"""

import os
import sys
from pathlib import Path
from datetime import date

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root.parent))  # 添加上级目录
sys.path.insert(0, str(project_root / "services"))  # 添加services目录

# 注意：不再清理模块，避免SQLAlchemy模型注册冲突

try:
    from fastapi import FastAPI, HTTPException, Query, Depends, status, File, UploadFile
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.security import HTTPBearer
    from fastapi.staticfiles import StaticFiles
    from sqlalchemy.orm import Session
    import uvicorn
    from typing import Optional, List
    from datetime import datetime, timedelta
    from pydantic import BaseModel
    import shutil
    import uuid
    from pathlib import Path
    
    # 导入项目模块
    from config import settings
    from utils.class_auto_import import ClassAutoImporter
    from database import engine, SessionLocal, get_db, Base
    from models import User, Student, Class as ClassModel, PhysicalTest, School
    from schemas import (
        UserCreate, UserUpdate, UserResponse,
        ChangePasswordRequest, ResetPasswordRequest, UserStatusToggle,
        StudentCreate, StudentUpdate, StudentResponse,
        ClassCreate, ClassUpdate, ClassResponse,
        PhysicalTestCreate, PhysicalTestUpdate, PhysicalTestResponse
    )
    from auth import AuthService, get_current_user
    from crud import user_crud, student_crud, class_crud, physical_test_crud
    
    # 导入中间件
    from middleware.rate_limiter import create_rate_limiter
    from middleware.security import create_security_middleware
    
except ImportError as e:
    print(f"缺少依赖包: {e}")
    print("请运行: pip install -r requirements.txt")
    exit(1)

# 创建FastAPI应用
app = FastAPI(
    title="体育教学辅助系统API",
    version="1.0.0",
    description="生产就绪的体育教学管理系统",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# 创建上传目录
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# 创建静态文件目录
STATIC_DIR = Path("static")
STATIC_DIR.mkdir(exist_ok=True)

# 挂载静态文件服务
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# 添加安全中间件 - 临时禁用
# security_config = {
#     "max_request_size": 10 * 1024 * 1024,  # 10MB
#     "max_input_length": 1000,
#     "allowed_hosts": ["localhost", "127.0.0.1", settings.domain] if hasattr(settings, 'domain') else ["localhost", "127.0.0.1"]
# }
# app.add_middleware(create_security_middleware(security_config))

# 添加限流中间件 - 临时禁用
# redis_url = getattr(settings, 'redis_url', None)
# rate_limiter = create_rate_limiter(redis_url)
# app.middleware("http")(rate_limiter)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 临时允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 安全配置
security = HTTPBearer()

# 创建数据库表
@app.on_event("startup")
async def startup_event():
    """应用启动时创建数据库表"""
    try:
        # 检查表是否存在，如果不存在才创建
        from sqlalchemy import inspect
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        if 'schools' not in existing_tables:
            # 只有当表不存在时才创建
            Base.metadata.create_all(bind=engine)
            print("✅ 数据库表创建成功")
        else:
            print("✅ 数据库表已存在，跳过创建")
        
        # 创建默认管理员用户 - 临时禁用
        # db = SessionLocal()
        # try:
        #     admin_user = user_crud.get_user_by_username(db, "admin")
        #     if not admin_user:
        #         admin_data = UserCreate(
        #             username="admin",
        #             email="admin@school.com",
        #             real_name="系统管理员",
        #             password="admin123",  # 短密码避免bcrypt限制
        #             role="admin"
        #         )
        #         user_crud.create_user(db, admin_data)
        #         print("✅ 默认管理员用户创建成功")
        # finally:
        #     db.close()
            
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")

# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.environment,
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    }

@app.get("/api/v1/debug/ethnicity")
async def debug_ethnicity_conversion(current_user: User = Depends(get_current_user)):
    """调试民族转换功能 - 需要管理员权限"""
    # 检查权限 - 只有管理员可以访问调试端点
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="权限不足，只有管理员可以访问调试端点")
    
    test_cases = [
        None, "", "01", "02", "汉族", "蒙古族", "han", "HAN", "null", "unknown"
    ]
    
    results = []
    for case in test_cases:
        converted = convert_ethnicity_to_chinese(case)
        results.append({
            "input": case,
            "output": converted,
            "type": str(type(case).__name__)
        })
    
    return {
        "message": "民族转换调试结果",
        "test_cases": results
    }

# 请求/响应模型
class LoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    real_name: str
    role: str
    status: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user_info: UserResponse

class FileUploadResponse(BaseModel):
    filename: str
    url: str
    size: int
    content_type: str

class SchoolInfoUpdate(BaseModel):
    schoolName: Optional[str] = None
    schoolLevel: Optional[str] = None
    principal: Optional[str] = None
    establishedYear: Optional[int] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    totalStudents: Optional[int] = None
    totalTeachers: Optional[int] = None
    campusArea: Optional[str] = None
    buildingArea: Optional[str] = None
    logoUrl: Optional[str] = None
    schoolImageUrl: Optional[str] = None

# 文件上传辅助函数
def validate_image_file(file: UploadFile) -> bool:
    """验证图片文件"""
    # 检查文件类型
    allowed_types = ["image/jpeg", "image/png", "image/jpg", "image/webp"]
    if file.content_type not in allowed_types:
        return False
    
    # 检查文件扩展名
    allowed_extensions = [".jpg", ".jpeg", ".png", ".webp"]
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in allowed_extensions:
        return False
    
    # 检查文件大小（最大5MB）
    if hasattr(file, 'size') and file.size > 5 * 1024 * 1024:
        return False
    
    return True

def validate_document_file(file: UploadFile) -> bool:
    """验证文档文件"""
    # 检查文件类型
    allowed_types = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "text/plain"
    ]
    if file.content_type not in allowed_types:
        return False
    
    # 检查文件扩展名
    allowed_extensions = [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".txt"]
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in allowed_extensions:
        return False
    
    # 检查文件大小（最大10MB）
    if hasattr(file, 'size') and file.size > 10 * 1024 * 1024:
        return False
    
    return True

def scan_file_for_virus(file_path: Path) -> bool:
    """简单的文件安全检查（生产环境应使用专业的病毒扫描）"""
    try:
        # 检查文件是否为空
        if file_path.stat().st_size == 0:
            return False
        
        # 检查文件头部是否包含可疑内容
        with open(file_path, 'rb') as f:
            header = f.read(1024)
            
        # 检查是否包含可执行文件标识
        suspicious_headers = [
            b'MZ',  # Windows PE
            b'\x7fELF',  # Linux ELF
            b'\xca\xfe\xba\xbe',  # Java class
            b'PK\x03\x04',  # ZIP (可能包含恶意脚本)
        ]
        
        for suspicious in suspicious_headers:
            if header.startswith(suspicious) and file_path.suffix.lower() not in ['.zip', '.jar', '.docx', '.xlsx']:
                return False
        
        return True
    except Exception:
        return False

def create_thumbnail(image_path: Path, thumbnail_size: tuple = (150, 150)) -> str:
    """创建缩略图"""
    try:
        from PIL import Image
        
        # 打开原图
        with Image.open(image_path) as img:
            # 创建缩略图
            img.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
            
            # 生成缩略图文件名
            thumbnail_name = f"thumb_{image_path.stem}{image_path.suffix}"
            thumbnail_path = image_path.parent / thumbnail_name
            
            # 保存缩略图
            img.save(thumbnail_path, optimize=True, quality=85)
            
            return f"/uploads/{image_path.parent.name}/{thumbnail_name}"
    except ImportError:
        # 如果没有PIL库，返回原图URL
        return f"/uploads/{image_path.parent.name}/{image_path.name}"
    except Exception:
        # 如果创建缩略图失败，返回原图URL
        return f"/uploads/{image_path.parent.name}/{image_path.name}"

def save_uploaded_file(file: UploadFile, upload_type: str = "general", user_id: int = None) -> dict:
    """保存上传的文件并返回详细信息"""
    # 生成唯一文件名
    file_extension = Path(file.filename).suffix.lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_filename = f"{upload_type}_{timestamp}_{uuid.uuid4().hex[:8]}{file_extension}"
    
    # 创建子目录
    upload_subdir = UPLOAD_DIR / upload_type
    upload_subdir.mkdir(exist_ok=True)
    
    # 保存文件
    file_path = upload_subdir / unique_filename
    
    try:
        # 保存文件内容
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 安全检查
        if not scan_file_for_virus(file_path):
            file_path.unlink()  # 删除可疑文件
            raise HTTPException(status_code=400, detail="文件安全检查失败")
        
        # 获取文件信息
        file_size = file_path.stat().st_size
        file_url = f"/uploads/{upload_type}/{unique_filename}"
        
        # 如果是图片，创建缩略图
        thumbnail_url = None
        if upload_type in ["avatar", "photo", "image"] and file_extension in [".jpg", ".jpeg", ".png", ".webp"]:
            thumbnail_url = create_thumbnail(file_path)
        
        return {
            "filename": unique_filename,
            "original_filename": file.filename,
            "url": file_url,
            "thumbnail_url": thumbnail_url,
            "size": file_size,
            "content_type": file.content_type,
            "upload_type": upload_type,
            "uploaded_by": user_id,
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        # 如果保存失败，清理文件
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

# 基础路由
@app.get("/")
async def root():
    return {
        "message": "体育教学辅助系统API",
        "version": "1.0.0",
        "status": "running",
        "sports-api": "FastAPI"
    }

# 重复的health端点已删除

# 认证相关路由
@app.post("/api/v1/auth/login")
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    try:
        print(f"登录请求: {login_data.username}")
        
        # 验证用户
        user = user_crud.authenticate_user(db, login_data.username, login_data.password)
        if not user:
            print("用户认证失败")
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        
        print(f"用户认证成功: {user.username}")
        
        # 创建访问令牌
        access_token_expires = timedelta(minutes=30)  # 使用固定值
        access_token = AuthService.create_access_token(
            data={"sub": str(user.id)}, expires_delta=access_token_expires
        )
        
        print("令牌创建成功")
        
        # 返回令牌和用户信息
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": 1800,  # 30分钟
            "user_info": {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
                "status": user.status.value if hasattr(user.status, 'value') else str(user.status)
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"登录异常: {str(e)}")
        raise HTTPException(status_code=500, detail=f"登录失败: {str(e)}")

@app.post("/api/v1/auth/register")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    try:
        user = user_crud.create_user(db, user_data)
        return {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
            "status": user.status.value if hasattr(user.status, 'value') else str(user.status),
            "message": "注册成功"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"注册失败: {str(e)}")

@app.get("/api/v1/auth/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "real_name": current_user.real_name,
        "role": current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role),
        "status": current_user.status.value if hasattr(current_user.status, 'value') else str(current_user.status)
    }

@app.get("/api/v1/auth/users")
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    role: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户列表（需要管理员权限）"""
    # 检查权限
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    skip = (page - 1) * page_size
    users, total = user_crud.get_users(db, skip=skip, limit=page_size, role=role, status=status, search=search)
    
    return {
        "items": [
            {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "email": user.email,
                "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
                "status": user.status.value if hasattr(user.status, 'value') else str(user.status),
                "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
                "created_at": user.created_at.isoformat()
            }
            for user in users
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }

# 用户管理API端点
@app.post("/api/v1/users/")
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建用户（管理员权限）"""
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以创建用户")
        
        # 创建用户
        new_user = user_crud.create_user(db, user_data)
        
        return {
            "message": "用户创建成功",
            "user": {
                "id": new_user.id,
                "username": new_user.username,
                "real_name": new_user.real_name,
                "email": new_user.email,
                "role": new_user.role.value,
                "status": new_user.status.value,
                "created_at": new_user.created_at.isoformat()
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建用户失败: {str(e)}")

@app.get("/api/v1/users/{user_id}")
async def get_user_detail(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户详情"""
    try:
        # 检查权限：管理员可以查看所有用户，普通用户只能查看自己
        if current_user.role.value != "admin" and current_user.id != user_id:
            raise HTTPException(status_code=403, detail="权限不足")
        
        user = user_crud.get_user(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        return {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role.value,
            "status": user.status.value,
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
            "created_at": user.created_at.isoformat(),
            "updated_at": user.updated_at.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取用户详情失败: {str(e)}")

@app.put("/api/v1/users/{user_id}")
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户信息"""
    try:
        # 检查权限：管理员可以更新所有用户，普通用户只能更新自己的基本信息
        if current_user.role.value != "admin" and current_user.id != user_id:
            raise HTTPException(status_code=403, detail="权限不足")
        
        # 普通用户不能修改角色和状态
        if current_user.role.value != "admin":
            if user_data.role is not None or user_data.status is not None:
                raise HTTPException(status_code=403, detail="普通用户不能修改角色和状态")
        
        updated_user = user_crud.update_user(db, user_id, user_data)
        if not updated_user:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        return {
            "message": "用户信息更新成功",
            "user": {
                "id": updated_user.id,
                "username": updated_user.username,
                "real_name": updated_user.real_name,
                "email": updated_user.email,
                "phone": updated_user.phone,
                "role": updated_user.role.value,
                "status": updated_user.status.value,
                "updated_at": updated_user.updated_at.isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新用户信息失败: {str(e)}")

@app.delete("/api/v1/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除用户（软删除）"""
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以删除用户")
        
        # 不能删除自己
        if current_user.id == user_id:
            raise HTTPException(status_code=400, detail="不能删除自己的账户")
        
        success = user_crud.delete_user(db, user_id)
        if not success:
            raise HTTPException(status_code=404, detail="用户不存在")
        
        return {"message": "用户删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除用户失败: {str(e)}")

# 密码管理API端点
@app.put("/api/v1/auth/change-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    try:
        success, message = user_crud.change_password(
            db, 
            current_user.id, 
            password_data.current_password, 
            password_data.new_password
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {"message": message}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"修改密码失败: {str(e)}")

@app.post("/api/v1/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    password_data: Optional[ResetPasswordRequest] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重置用户密码（管理员权限）"""
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以重置密码")
        
        new_password = password_data.new_password if password_data else None
        success, message, temp_password = user_crud.reset_password(db, user_id, new_password)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        response = {"message": message}
        if temp_password:
            response["temporary_password"] = temp_password
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重置密码失败: {str(e)}")

@app.put("/api/v1/users/{user_id}/toggle-status")
async def toggle_user_status(
    user_id: int,
    status_data: UserStatusToggle,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """切换用户状态（管理员权限）"""
    try:
        # 检查权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以切换用户状态")
        
        # 不能禁用自己
        if current_user.id == user_id and status_data.status != StatusEnum.active:
            raise HTTPException(status_code=400, detail="不能禁用自己的账户")
        
        success, message = user_crud.toggle_user_status(db, user_id, status_data.status)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {"message": message}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"切换用户状态失败: {str(e)}")

# 辅助函数
def load_student_class_mapping():
    """加载学生班级映射"""
    try:
        import json
        from pathlib import Path
        mapping_file = Path(__file__).parent / "student_class_mapping.json"
        if mapping_file.exists():
            with open(mapping_file, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {}

# 全局映射缓存
_student_class_mapping = None

def get_student_class_mapping():
    """获取学生班级映射（带缓存）"""
    global _student_class_mapping
    if _student_class_mapping is None:
        _student_class_mapping = load_student_class_mapping()
    return _student_class_mapping

def get_student_grade(db: Session, student_id: int) -> str:
    """获取学生年级"""
    try:
        mapping = get_student_class_mapping()
        student_info = mapping.get(str(student_id))
        if student_info:
            grade_code = student_info.get('grade', '11')
            # 使用班级编码工具转换年级编码为中文名称
            from utils.class_code_utils import ClassCodeUtils
            grade_name = ClassCodeUtils.GRADE_MAP.get(grade_code)
            if grade_name:
                # 提取年级部分，去掉学段前缀
                if "一年级" in grade_name:
                    return "一年级"
                elif "二年级" in grade_name:
                    return "二年级"
                elif "三年级" in grade_name:
                    return "三年级"
                elif "四年级" in grade_name:
                    return "四年级"
                elif "五年级" in grade_name:
                    return "五年级"
                elif "六年级" in grade_name:
                    return "六年级"
                else:
                    return grade_name
            return "一年级"  # 默认值
        return "一年级"  # 默认值
    except Exception:
        return "未分班"

def get_student_education_id(db: Session, student_id: int) -> str:
    """获取学生教育ID"""
    try:
        # 直接查询学生记录
        student = db.query(Student).filter(Student.id == student_id).first()
        if student and hasattr(student, 'education_id') and student.education_id:
            return student.education_id
        return ""  # 空值，不自动生成
    except Exception as e:
        print(f"获取教育ID失败: {e}")
        return ""

def calculate_age(birth_date):
    """计算年龄"""
    if not birth_date:
        return None
    
    from datetime import date
    today = date.today()
    age = today.year - birth_date.year
    
    # 检查是否还没过生日
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    
    return age

def convert_ethnicity_to_chinese(ethnicity_code: str) -> str:
    """将民族代码转换为中文名称"""
    # print(f"🔍 民族转换调试 - 输入: '{ethnicity_code}' (类型: {type(ethnicity_code)})")  # 移除调试输出
    
    if not ethnicity_code:
        # print(f"  -> 空值，返回默认: '汉族'")  # 移除调试输出
        return "汉族"
    
    # 如果已经是中文，直接返回
    if all('\u4e00' <= char <= '\u9fff' for char in ethnicity_code if char.strip()):
        # print(f"  -> 已经是中文，直接返回: '{ethnicity_code}'")  # 移除调试输出
        return ethnicity_code
    
    # 民族代码映射表 - 支持单数字和双数字格式
    ethnicity_map = {
        # 双数字格式
        '01': '汉族', '02': '蒙古族', '03': '回族', '04': '藏族', '05': '维吾尔族',
        '06': '苗族', '07': '彝族', '08': '壮族', '09': '布依族', '10': '朝鲜族',
        '11': '满族', '12': '侗族', '13': '瑶族', '14': '白族', '15': '土家族',
        '16': '哈尼族', '17': '哈萨克族', '18': '傣族', '19': '黎族', '20': '傈僳族',
        '21': '佤族', '22': '畲族', '23': '高山族', '24': '拉祜族', '25': '水族',
        '26': '东乡族', '27': '纳西族', '28': '景颇族', '29': '柯尔克孜族', '30': '土族',
        '31': '达斡尔族', '32': '仫佬族', '33': '羌族', '34': '布朗族', '35': '撒拉族',
        '36': '毛南族', '37': '仡佬族', '38': '锡伯族', '39': '阿昌族', '40': '普米族',
        '41': '塔吉克族', '42': '怒族', '43': '乌孜别克族', '44': '俄罗斯族', '45': '鄂温克族',
        '46': '德昂族', '47': '保安族', '48': '裕固族', '49': '京族', '50': '塔塔尔族',
        '51': '独龙族', '52': '鄂伦春族', '53': '赫哲族', '54': '门巴族', '55': '珞巴族',
        '56': '基诺族',
        # 单数字格式（兼容性）
        '1': '汉族', '2': '蒙古族', '3': '回族', '4': '藏族', '5': '维吾尔族',
        '6': '苗族', '7': '彝族', '8': '壮族', '9': '布依族',
        # 英文代码
        'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'tibetan': '藏族',
        'uygur': '维吾尔族', 'miao': '苗族', 'yi': '彝族', 'zhuang': '壮族',
        # 其他可能的值
        'null': '汉族', 'none': '汉族', '': '汉族', 'unknown': '汉族'
    }
    
    # 转换为小写进行匹配
    code_lower = str(ethnicity_code).lower().strip()
    # print(f"  -> 转换为小写: '{code_lower}'")  # 移除调试输出
    
    result = ethnicity_map.get(code_lower, '汉族')  # 默认返回汉族而不是原值
    # print(f"  -> 映射结果: '{result}'")  # 移除调试输出
    
    return result
def get_student_origin(db: Session, student_id: int) -> str:
    """获取学生来源（籍贯）"""
    try:
        # 获取学生信息
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student or not student.student_no:
            return "未知"
        
        # 检查学籍号格式并提取身份证号
        student_no = student.student_no
        if student_no.startswith('G') and len(student_no) == 19:
            id_card = student_no[1:]  # 去掉G，得到身份证号
            
            from utils.id_card_utils import IDCardUtils
            if IDCardUtils.validate_id_card(id_card):
                info = IDCardUtils.parse_id_card(id_card)
                if info and info.is_valid and info.province:
                    return info.province
        
        return "未知"
    except Exception as e:
        print(f"获取学生来源失败: {e}")
        return "未知"
def get_student_home_address(db: Session, student_id: int) -> str:
    """获取学生家庭住址"""
    try:
        # 直接查询学生记录
        student = db.query(Student).filter(Student.id == student_id).first()
        if student and hasattr(student, 'home_address') and student.home_address:
            return student.home_address
        return ""
    except Exception as e:
        print(f"获取家庭住址失败: {e}")
        return ""

def get_student_class_name(db: Session, student_id: int) -> str:
    """获取学生班级名称"""
    try:
        mapping = get_student_class_mapping()
        student_info = mapping.get(str(student_id))
        if student_info:
            class_code = student_info.get('class_name', '11011')
            # 使用班级编码工具解析班级编码
            from utils.class_code_utils import ClassCodeUtils
            class_info = ClassCodeUtils.parse_class_code(class_code)
            if class_info:
                return f"{class_info.campus_name}{class_info.class_number}班"
            else:
                # 如果不是标准编码，尝试提取班级号
                import re
                match = re.search(r'(\d+)班', class_code)
                if match:
                    class_number = match.group(1)
                    return f"主校区{class_number}班"
                return class_code
        return "主校区1班"  # 默认值
    except Exception:
        return "未分班"

# 学生管理路由
@app.get("/api/v1/students/")
async def get_students(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    name: Optional[str] = Query(None),
    grade: Optional[str] = Query(None),
    className: Optional[str] = Query(None),
    gender: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学生列表"""
    skip = (page - 1) * page_size
    students, total = student_crud.get_students(
        db, skip=skip, limit=page_size, 
        grade=grade, class_name=className, gender=gender, search=name
    )
    
    return {
        "items": [
            {
                "id": student.id,
                "grade": get_student_grade(db, student.id),
                "className": get_student_class_name(db, student.id),
                "educationId": student.student_no,  # 学籍号
                "studentId": student.education_id or "",  # 教育ID
                "ethnicity": convert_ethnicity_to_chinese(student.ethnicity) or "汉族",  # 民族（强制转换为中文）
                "name": student.real_name,
                "gender": student.gender.value if hasattr(student.gender, 'value') else str(student.gender),
                "birthDate": student.birth_date.isoformat() if student.birth_date else None,
                "age": calculate_age(student.birth_date),
                "homeAddress": student.home_address or "",  # 家庭住址
                "origin": get_student_origin(db, student.id),  # 学生来源（籍贯）
                "phone": "",  # 从家庭信息获取
                "status": student.status.value if hasattr(student.status, 'value') else str(student.status),
                "createdAt": student.created_at.strftime("%Y-%m-%d")
            }
            for student in students
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }

@app.post("/api/v1/students/")
async def create_student(
    student: StudentCreate, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建学生"""
    try:
        new_student = student_crud.create_student(db, student)
        return {
            "id": new_student.id,
            "grade": get_student_grade(db, new_student.id),
            "className": get_student_class_name(db, new_student.id),
            "educationId": new_student.student_no,  # 学籍号
            "studentId": new_student.education_id or "",  # 教育ID
            "ethnicity": convert_ethnicity_to_chinese(new_student.ethnicity) or "汉族",  # 民族（强制转换为中文）
            "name": new_student.real_name,
            "gender": new_student.gender.value if hasattr(new_student.gender, 'value') else str(new_student.gender),
            "birthDate": new_student.birth_date.isoformat() if new_student.birth_date else None,
            "age": calculate_age(new_student.birth_date),
            "homeAddress": new_student.home_address or "",  # 家庭住址
            "origin": get_student_origin(db, new_student.id),  # 学生来源（籍贯）
            "status": new_student.status.value if hasattr(new_student.status, 'value') else str(new_student.status),
            "createdAt": new_student.created_at.strftime("%Y-%m-%d")
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建学生失败: {str(e)}")

@app.post("/api/v1/students/batch-import")
async def batch_import_students(
    import_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """智能批量导入学生（包含班级自动导入）"""
    try:
        students_data = import_data.get('students', [])
        import_mode = import_data.get('mode', 'incremental')  # incremental, overwrite, update
        auto_create_classes = import_data.get('auto_create_classes', True)  # 是否自动创建班级
        
        if not students_data:
            raise HTTPException(status_code=400, detail="没有学生数据")
        
        # 1. 班级自动导入处理
        class_import_result = None
        if auto_create_classes:
            try:
                class_importer = ClassAutoImporter(db)
                class_import_result = class_importer.process_student_import(students_data)
            except Exception as e:
                print(f"班级自动导入失败: {str(e)}")
                # 班级导入失败不影响学生导入，继续执行
        
        results = {
            'total': len(students_data),
            'created': 0,
            'updated': 0,
            'skipped': 0,
            'errors': [],
            'class_import': class_import_result  # 添加班级导入结果
        }
        
        for index, student_data in enumerate(students_data):
            try:
                # 每处理100个学生输出一次进度
                if (index + 1) % 100 == 0:
                    print(f"批量导入进度: {index + 1}/{len(students_data)}")
                
                # 数据验证和格式化
                formatted_data = format_student_data(student_data)
                
                # 提取班级和年级信息
                grade_info = formatted_data.pop('grade', None)
                class_info = formatted_data.pop('class_name', None)
                
                # 根据导入模式处理
                if import_mode == 'overwrite':
                    # 全量覆盖模式：先删除现有数据，再创建新数据
                    existing_student = None
                    if formatted_data.get('student_no'):
                        existing_student = student_crud.get_student_by_no(db, formatted_data['student_no'])
                    elif formatted_data.get('education_id'):
                        existing_student = db.query(Student).filter(Student.education_id == formatted_data['education_id']).first()
                    
                    if existing_student:
                        # 删除现有学生
                        student_crud.delete_student(db, existing_student.id)
                    
                    # 创建新学生
                    student_create = StudentCreate(**formatted_data)
                    new_student = student_crud.create_student(db, student_create)
                    
                    # 创建学生班级关联
                    if grade_info and class_info:
                        create_student_class_relation_from_names(db, new_student.id, grade_info, class_info)
                    
                    results['created'] += 1
                    
                elif import_mode == 'update':
                    # 按索引更新模式：根据学籍号或教育ID查找并更新
                    existing_student = None
                    
                    # 优先按学籍号查找
                    if formatted_data.get('student_no'):
                        existing_student = student_crud.get_student_by_no(db, formatted_data['student_no'])
                    
                    # 如果没找到，按教育ID查找
                    if not existing_student and formatted_data.get('education_id'):
                        existing_student = db.query(Student).filter(Student.education_id == formatted_data['education_id']).first()
                    
                    if existing_student:
                        # 更新现有学生
                        student_update = StudentUpdate(**{k: v for k, v in formatted_data.items() if v is not None})
                        updated_student = student_crud.update_student(db, existing_student.id, student_update)
                        
                        # 更新学生班级关联
                        if grade_info and class_info:
                            create_student_class_relation_from_names(db, existing_student.id, grade_info, class_info)
                        
                        results['updated'] += 1
                    else:
                        # 如果找不到，创建新学生
                        student_create = StudentCreate(**formatted_data)
                        new_student = student_crud.create_student(db, student_create)
                        
                        # 创建学生班级关联
                        if grade_info and class_info:
                            create_student_class_relation_from_names(db, new_student.id, grade_info, class_info)
                        
                        results['created'] += 1
                        
                else:  # incremental 增量导入模式
                    # 检查是否已存在
                    existing_student = None
                    if formatted_data.get('student_no'):
                        existing_student = student_crud.get_student_by_no(db, formatted_data['student_no'])
                    
                    if not existing_student and formatted_data.get('education_id'):
                        existing_student = db.query(Student).filter(Student.education_id == formatted_data['education_id']).first()
                    
                    if existing_student:
                        results['skipped'] += 1
                    else:
                        # 创建新学生
                        student_create = StudentCreate(**formatted_data)
                        new_student = student_crud.create_student(db, student_create)
                        
                        # 创建学生班级关联
                        if grade_info and class_info:
                            create_student_class_relation_from_names(db, new_student.id, grade_info, class_info)
                        
                        results['created'] += 1
                        
            except Exception as e:
                results['errors'].append({
                    'row': index + 1,
                    'data': student_data,
                    'error': str(e)
                })
        
        # 构建返回消息
        message_parts = [f"学生导入完成：创建 {results['created']} 个，更新 {results['updated']} 个，跳过 {results['skipped']} 个"]
        
        if results['errors']:
            message_parts.append(f"错误 {len(results['errors'])} 个")
        
        if class_import_result and 'summary' in class_import_result:
            message_parts.append(f"班级：创建 {class_import_result['summary']['created_count']} 个，已存在 {class_import_result['summary']['existing_count']} 个")
        
        return {
            'success': True,
            'message': "；".join(message_parts),
            'results': results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量导入失败: {str(e)}")

def format_student_data(student_data: dict) -> dict:
    """格式化学生数据"""
    formatted = {}
    
    # 字段映射 - 移除身份证号字段，从学籍号中提取
    field_mapping = {
        '姓名': 'real_name',
        '学籍号': 'student_no', 
        '教育ID': 'education_id',
        '性别': 'gender',
        '出生日期': 'birth_date',
        '年级': 'grade',
        '班级': 'class_name',
        '民族': 'ethnicity',
        '家庭住址': 'home_address'
    }
    
    for chinese_field, english_field in field_mapping.items():
        if chinese_field in student_data and student_data[chinese_field]:
            value = student_data[chinese_field]
            
            # 特殊处理
            if english_field == 'gender':
                formatted[english_field] = 'male' if value in ['男', 'M', 'Male', '1'] else 'female'
            elif english_field == 'birth_date':
                if isinstance(value, str):
                    try:
                        # 尝试解析日期
                        from datetime import datetime
                        if '/' in value:
                            date_obj = datetime.strptime(value, '%Y/%m/%d')
                        elif '-' in value:
                            date_obj = datetime.strptime(value, '%Y-%m-%d')
                        else:
                            date_obj = datetime.strptime(value, '%Y%m%d')
                        formatted[english_field] = date_obj.date()
                    except:
                        formatted[english_field] = date(2010, 1, 1)  # 默认日期
                else:
                    formatted[english_field] = value
            elif english_field in ['grade', 'class_name']:
                # 年级和班级信息暂存，稍后处理
                formatted[english_field] = str(value).strip() if value else None
            else:
                formatted[english_field] = str(value).strip() if value else None
    
    # 从学籍号中提取身份证信息 - 这是核心功能
    student_no = formatted.get('student_no')
    if student_no and isinstance(student_no, str) and student_no.startswith('G') and len(student_no) == 19:
        # 提取身份证号（去掉开头的G）
        id_card = student_no[1:]  # 去掉G，得到18位身份证号
        
        try:
            from utils.id_card_utils import IDCardUtils
            # print(f"从学籍号 {student_no} 中提取身份证号: {id_card}")  # 移除调试输出
            
            # 验证身份证号有效性
            if IDCardUtils.validate_id_card(id_card):
                # 使用身份证信息自动填充缺失的字段
                auto_filled = IDCardUtils.auto_fill_student_info(formatted, id_card)
                
                # 提取详细信息用于日志
                id_info = IDCardUtils.parse_id_card(id_card)
                if id_info.is_valid:
                    # print(f"学籍号信息提取成功:")  # 移除调试输出
                    # print(f"  - 学籍号: {student_no}")
                    # print(f"  - 身份证号: {id_card}")
                    # print(f"  - 出生日期: {id_info.birth_date}")
                    # print(f"  - 性别: {'男' if id_info.gender == 'male' else '女'}")
                    # print(f"  - 年龄: {id_info.age}岁")
                    # print(f"  - 籍贯: {id_info.province}")
                    
                    # 更新格式化数据
                    formatted.update(auto_filled)
                # else:
                #     print(f"从学籍号提取的身份证号格式无效: {id_card}")  # 移除调试输出
            # else:
            #     print(f"从学籍号提取的身份证号验证失败: {id_card}")  # 移除调试输出
        except Exception as e:
            # print(f"从学籍号提取身份证信息失败: {e}")  # 移除调试输出
            pass
    # elif student_no:
    #     print(f"学籍号格式不符合G+身份证号规范: {student_no}")  # 移除调试输出
    
    # 设置默认值
    if 'ethnicity' not in formatted or not formatted['ethnicity']:
        formatted['ethnicity'] = '汉族'
    else:
        # 转换民族代码为中文
        formatted['ethnicity'] = convert_ethnicity_to_chinese(formatted['ethnicity'])
    
    if 'enrollment_date' not in formatted:
        formatted['enrollment_date'] = date.today()
    
    # 如果没有学籍号，自动生成
    if not formatted.get('student_no'):
        import time
        import random
        formatted['student_no'] = f"STU{int(time.time())}{random.randint(1000, 9999)}"
    
    return formatted

def update_student_class_mapping(student_id: int, grade: str = None, class_name: str = None):
    """更新学生班级映射"""
    try:
        import json
        from pathlib import Path
        from utils.class_code_utils import ClassCodeUtils
        
        mapping_file = Path(__file__).parent / "student_class_mapping.json"
        
        # 读取现有映射
        mapping = {}
        if mapping_file.exists():
            with open(mapping_file, 'r', encoding='utf-8') as f:
                mapping = json.load(f)
        
        # 处理年级和班级信息
        if grade or class_name:
            # 转换年级信息
            grade_code = convert_grade_to_code(grade) if grade else "11"
            
            # 转换班级信息
            class_code = convert_class_to_code(class_name, grade_code) if class_name else "11011"
            
            mapping[str(student_id)] = {
                "class_id": 1,  # 默认班级ID
                "class_name": class_code,
                "grade": grade_code,
                "grade_level": get_grade_level_from_code(grade_code)
            }
            
            # 保存映射
            with open(mapping_file, 'w', encoding='utf-8') as f:
                json.dump(mapping, f, ensure_ascii=False, indent=2)
            
            # 清除缓存，强制重新加载
            global _student_class_mapping
            _student_class_mapping = None
            
    except Exception as e:
        print(f"更新学生班级映射失败: {e}")

def create_student_class_relation_from_names(db: Session, student_id: int, grade: str, class_name: str):
    """根据年级和班级名称创建学生班级关联"""
    try:
        from utils.class_student_count import create_student_class_relation
        
        # 查找对应的班级
        class_obj = db.query(ClassModel).filter(
            ClassModel.grade == grade,
            ClassModel.class_name == class_name
        ).first()
        
        if class_obj:
            # 创建学生班级关联
            success = create_student_class_relation(db, student_id, class_obj.id)
            if success:
                print(f"成功创建学生 {student_id} 与班级 {class_obj.id} ({grade} {class_name}) 的关联")
            else:
                print(f"创建学生 {student_id} 与班级 {class_obj.id} 的关联失败")
        else:
            print(f"未找到班级: {grade} {class_name}")
            
    except Exception as e:
        print(f"创建学生班级关联失败: {str(e)}")

def convert_grade_to_code(grade_name: str) -> str:
    """将年级名称转换为编码"""
    if not grade_name:
        return "11"
    
    # 如果已经是编码格式，直接返回
    if grade_name.isdigit() and len(grade_name) == 2:
        return grade_name
    
    # 中文年级名称映射
    grade_mapping = {
        "一年级": "11", "小学一年级": "11",
        "二年级": "12", "小学二年级": "12", 
        "三年级": "13", "小学三年级": "13",
        "四年级": "14", "小学四年级": "14",
        "五年级": "15", "小学五年级": "15",
        "六年级": "16", "小学六年级": "16",
        "七年级": "21", "初中一年级": "21", "初一": "21",
        "八年级": "22", "初中二年级": "22", "初二": "22",
        "九年级": "23", "初中三年级": "23", "初三": "23",
        "高一": "31", "高中一年级": "31",
        "高二": "32", "高中二年级": "32",
        "高三": "33", "高中三年级": "33"
    }
    
    return grade_mapping.get(grade_name, "11")

def convert_class_to_code(class_name: str, grade_code: str = "11") -> str:
    """将班级名称转换为编码"""
    if not class_name:
        return f"{grade_code}011"  # 默认主校区1班
    
    # 如果已经是编码格式，直接返回
    if class_name.isdigit() and len(class_name) == 5:
        return class_name
    
    # 解析班级名称
    import re
    
    # 提取校区信息
    campus_id = 1  # 默认主校区
    if "分校区" in class_name or "分校" in class_name:
        campus_id = 2
    
    # 提取班级号
    class_number = 1  # 默认1班
    match = re.search(r'(\d+)班', class_name)
    if match:
        class_number = int(match.group(1))
        if class_number > 9:
            class_number = 1  # 超出范围时使用默认值
    
    # 生成班级编码
    try:
        from utils.class_code_utils import ClassCodeUtils
        return ClassCodeUtils.generate_class_code(grade_code, campus_id, class_number)
    except:
        return f"{grade_code}0{campus_id}{class_number}"

def get_grade_level_from_code(grade_code: str) -> int:
    """根据年级编码获取年级级别"""
    grade_level_mapping = {
        "11": 1, "12": 2, "13": 3, "14": 4, "15": 5, "16": 6,
        "21": 7, "22": 8, "23": 9,
        "31": 10, "32": 11, "33": 12,
        "41": 13, "42": 14, "43": 15, "44": 16
    }
    return grade_level_mapping.get(grade_code, 1)

@app.get("/api/v1/students/{student_id}")
async def get_student(
    student_id: int, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个学生信息"""
    student = student_crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    return {
        "id": student.id,
        "name": student.real_name,
        "gender": student.gender.value if hasattr(student.gender, 'value') else str(student.gender),
        "educationId": student.student_no,
        "birthDate": student.birth_date.isoformat() if student.birth_date else None,
        "status": student.status.value if hasattr(student.status, 'value') else str(student.status)
    }

@app.put("/api/v1/students/{student_id}")
async def update_student(
    student_id: int, 
    student_data: StudentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新学生信息"""
    try:
        updated_student = student_crud.update_student(db, student_id, student_data)
        if not updated_student:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        return {
            "id": updated_student.id,
            "name": updated_student.real_name,
            "gender": updated_student.gender.value if hasattr(updated_student.gender, 'value') else str(updated_student.gender),
            "educationId": updated_student.student_no,
            "status": updated_student.status.value if hasattr(updated_student.status, 'value') else str(updated_student.status)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新学生信息失败: {str(e)}")

@app.delete("/api/v1/students/permanent")
async def permanently_delete_all_students(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """永久删除所有学生信息（物理删除，不可恢复）"""
    try:
        # 检查权限 - 只有管理员可以执行此操作
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以永久删除学生信息")
        
        # 获取所有学生数量（包括已删除的）
        total_students = db.query(Student).count()
        
        if total_students == 0:
            return {"message": "没有学生信息需要删除", "deleted_count": 0}
        
        # 永久删除所有学生
        deleted_count = student_crud.permanently_delete_all_students(db)
        
        return {
            "message": f"成功永久删除 {deleted_count} 个学生信息",
            "deleted_count": deleted_count,
            "warning": "此操作不可恢复"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"永久删除学生信息失败: {str(e)}")

@app.delete("/api/v1/students/")
async def delete_all_students(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """清空所有学生信息（软删除）"""
    try:
        # 检查权限 - 只有管理员可以执行此操作
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以清空学生信息")
        
        # 获取所有学生数量
        students, total = student_crud.get_students(db, skip=0, limit=999999)
        
        if total == 0:
            return {"message": "没有学生信息需要清空", "deleted_count": 0}
        
        # 批量删除所有学生
        deleted_count = student_crud.delete_all_students(db)
        
        return {
            "message": f"成功清空 {deleted_count} 个学生信息",
            "deleted_count": deleted_count
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空学生信息失败: {str(e)}")

@app.delete("/api/v1/students/{student_id}")
async def delete_student(
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除学生"""
    try:
        success = student_crud.delete_student(db, student_id)
        if not success:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        return {"message": "学生删除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除学生失败: {str(e)}")

# 班级管理路由
@app.get("/api/v1/classes/")
async def get_classes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取班级列表"""
    try:
        from utils.class_student_count import ClassStudentCountManager
        
        classes, total = class_crud.get_classes(db)
        count_manager = ClassStudentCountManager(db)
        
        class_list = []
        need_commit = False
        
        for cls in classes:
            # 计算实际学生人数
            actual_count = count_manager.calculate_class_student_count(cls.id)
            
            # 如果数据库中的人数不准确，更新它
            if cls.current_student_count != actual_count:
                cls.current_student_count = actual_count
                need_commit = True
            
            class_list.append({
                "id": cls.id,
                "grade": cls.grade,
                "className": cls.class_name,
                "coach": cls.class_teacher_name,
                "physicalTeacher": cls.assistant_teacher_name,
                "maxStudentCount": cls.max_student_count,
                "currentStudentCount": cls.current_student_count,
                "status": cls.status.value if hasattr(cls.status, 'value') else str(cls.status),
                "description": f"{cls.grade} {cls.class_name}",
                "createdAt": cls.created_at.strftime("%Y-%m-%d") if cls.created_at else ""
            })
        
        # 只有在需要时才提交一次
        if need_commit:
            db.commit()
        
        return {
            "items": class_list,
            "total": total,
            "page": 1,
            "pageSize": len(class_list),
            "loading": False
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级列表失败: {str(e)}")

@app.post("/api/v1/classes/")
async def create_class(
    class_data: ClassCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建班级"""
    try:
        new_class = class_crud.create_class(db, class_data)
        return {
            "id": new_class.id,
            "grade": new_class.grade,
            "className": new_class.class_name,
            "coach": new_class.class_teacher_name,
            "physicalTeacher": new_class.assistant_teacher_name,
            "status": new_class.status.value if hasattr(new_class.status, 'value') else str(new_class.status),
            "createdAt": new_class.created_at.strftime("%Y-%m-%d")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建班级失败: {str(e)}")

@app.get("/api/v1/classes/{class_id}")
async def get_class(
    class_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个班级信息"""
    class_info = class_crud.get_class(db, class_id)
    if not class_info:
        raise HTTPException(status_code=404, detail="班级不存在")
    
    return {
        "id": class_info.id,
        "grade": class_info.grade,
        "className": class_info.class_name,
        "coach": class_info.class_teacher_name,
        "physicalTeacher": class_info.assistant_teacher_name,
        "status": class_info.status.value if hasattr(class_info.status, 'value') else str(class_info.status)
    }

@app.put("/api/v1/classes/{class_id}")
async def update_class(
    class_id: int, 
    class_data: ClassUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新班级信息"""
    try:
        updated_class = class_crud.update_class(db, class_id, class_data)
        if not updated_class:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return {
            "id": updated_class.id,
            "grade": updated_class.grade,
            "className": updated_class.class_name,
            "coach": updated_class.class_teacher_name,
            "physicalTeacher": updated_class.assistant_teacher_name,
            "status": updated_class.status.value if hasattr(updated_class.status, 'value') else str(updated_class.status)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新班级信息失败: {str(e)}")

@app.delete("/api/v1/classes/clear-all")
async def clear_all_classes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """清除所有班级"""
    try:
        # 检查用户权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="只有管理员可以执行此操作")
        
        # 获取所有班级数量
        total_count = db.query(ClassModel).count()
        
        if total_count == 0:
            return {"message": "没有班级需要清除", "deleted_count": 0}
        
        # 删除所有班级（会级联删除相关的学生班级关联）
        deleted_count = db.query(ClassModel).delete()
        db.commit()
        
        return {
            "message": f"成功清除了 {deleted_count} 个班级",
            "deleted_count": deleted_count
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"清除班级失败: {str(e)}")

@app.delete("/api/v1/classes/{class_id}")
async def delete_class(
    class_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除班级"""
    try:
        success = class_crud.delete_class(db, class_id)
        if not success:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return {"message": "班级删除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除班级失败: {str(e)}")

@app.get("/api/v1/classes/codes/generate")
async def generate_class_code(
    grade_code: str = Query(..., description="年级编码 (如11=小学一年级, 21=初中一年级)"),
    campus_id: int = Query(..., description="校区ID (1=主校区, 2=分校区)"),
    class_number: int = Query(..., description="班级号 (1-9)"),
    current_user: User = Depends(get_current_user)
):
    """生成班级编码"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        code = ClassCodeUtils.generate_class_code(grade_code, campus_id, class_number)
        info = ClassCodeUtils.parse_class_code(code)
        
        return {
            "code": code,
            "info": {
                "campus_name": info.campus_name,
                "grade_name": info.grade_name,
                "class_name": info.class_name,
                "full_name": info.full_name
            }
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成班级编码失败: {str(e)}")

@app.get("/api/v1/classes/codes/parse/{class_code}")
async def parse_class_code(
    class_code: str,
    current_user: User = Depends(get_current_user)
):
    """解析班级编码"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        info = ClassCodeUtils.parse_class_code(class_code)
        if not info:
            raise HTTPException(status_code=400, detail="班级编码格式不正确")
        
        return {
            "code": class_code,
            "campus_id": info.campus_id,
            "grade_code": info.grade_code,
            "class_number": info.class_number,
            "campus_name": info.campus_name,
            "grade_name": info.grade_name,
            "class_name": info.class_name,
            "full_name": info.full_name
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析班级编码失败: {str(e)}")

@app.get("/api/v1/classes/codes/validate/{class_code}")
async def validate_class_code(
    class_code: str,
    current_user: User = Depends(get_current_user)
):
    """验证班级编码"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        is_valid = ClassCodeUtils.validate_class_code(class_code)
        
        result = {
            "code": class_code,
            "is_valid": is_valid
        }
        
        if is_valid:
            info = ClassCodeUtils.parse_class_code(class_code)
            if info:
                result["info"] = {
                    "campus_name": info.campus_name,
                    "grade_name": info.grade_name,
                    "class_name": info.class_name,
                    "full_name": info.full_name
                }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"验证班级编码失败: {str(e)}")

@app.get("/api/v1/classes/codes/search")
async def search_class_codes(
    keyword: str = Query(..., description="搜索关键词"),
    limit: int = Query(20, ge=1, le=100, description="返回结果数量"),
    current_user: User = Depends(get_current_user)
):
    """搜索班级编码"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        results = ClassCodeUtils.search_class_codes(keyword)
        
        # 限制返回结果数量
        limited_results = results[:limit]
        
        return {
            "keyword": keyword,
            "total_found": len(results),
            "returned": len(limited_results),
            "results": [
                {
                    "code": code,
                    "campus_name": info.campus_name,
                    "grade_name": info.grade_name,
                    "class_name": info.class_name,
                    "full_name": info.full_name
                }
                for code, info in limited_results
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索班级编码失败: {str(e)}")

@app.get("/api/v1/classes/codes/statistics")
async def get_class_code_statistics(
    current_user: User = Depends(get_current_user)
):
    """获取班级编码统计信息"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        stats = ClassCodeUtils.get_class_statistics()
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

@app.get("/api/v1/classes/code/{class_code}")
async def get_class_by_code(
    class_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """根据班级编码获取班级信息"""
    try:
        from utils.class_code_utils import ClassCodeUtils
        
        # 验证班级编码格式
        if not ClassCodeUtils.validate_class_code(class_code):
            raise HTTPException(status_code=400, detail="班级编码格式不正确")
        
        class_obj = class_crud.get_class_by_code(db, class_code)
        if not class_obj:
            raise HTTPException(status_code=404, detail="班级不存在")
        
        return {
            "id": class_obj.id,
            "className": class_obj.class_name,
            "classCode": class_obj.class_code,
            "grade": class_obj.grade,
            "gradeLevel": class_obj.grade_level,
            "academicYear": class_obj.academic_year,
            "classTeacherName": class_obj.class_teacher_name,
            "assistantTeacherName": class_obj.assistant_teacher_name,
            "maxStudentCount": class_obj.max_student_count,
            "currentStudentCount": class_obj.current_student_count,
            "status": class_obj.status.value,
            "startDate": class_obj.start_date.strftime("%Y-%m-%d"),
            "endDate": class_obj.end_date.strftime("%Y-%m-%d") if class_obj.end_date else None,
            "createdAt": class_obj.created_at.strftime("%Y-%m-%d")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级信息失败: {str(e)}")

@app.post("/api/v1/classes/refresh-student-count")
async def refresh_all_classes_student_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """刷新所有班级的学生人数"""
    try:
        from utils.class_student_count import ClassStudentCountManager
        
        count_manager = ClassStudentCountManager(db)
        result = count_manager.update_all_classes_student_count()
        
        return {
            "success": True,
            "message": f"成功更新 {result['updated_count']} 个班级的学生人数",
            "result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刷新班级学生人数失败: {str(e)}")

@app.get("/api/v1/classes/{class_id}/student-count")
async def get_class_student_count_info(
    class_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取班级学生人数详细信息"""
    try:
        from utils.class_student_count import ClassStudentCountManager
        
        count_manager = ClassStudentCountManager(db)
        info = count_manager.get_class_student_count_info(class_id)
        
        if 'error' in info:
            raise HTTPException(status_code=404, detail=info['error'])
        
        return info
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取班级学生人数信息失败: {str(e)}")

# 体测管理路由
@app.get("/api/v1/physical-test/records")
async def get_physical_test_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    grade: Optional[str] = Query(None),
    className: Optional[str] = Query(None),
    gender: Optional[str] = Query(None),
    approved: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取体测记录列表"""
    skip = (page - 1) * page_size
    tests, total = physical_test_crud.get_physical_tests(
        db, skip=skip, limit=page_size, grade=grade, is_official=approved
    )
    
    return {
        "items": [
            {
                "id": test.id,
                "studentName": test.student.real_name if test.student else "未知学生",
                "educationId": test.student.student_no if test.student else "",
                "gender": test.student.gender.value if test.student and hasattr(test.student.gender, 'value') else "unknown",
                "grade": "未分班",  # 需要通过班级关联获取
                "className": "未分班",
                "testDate": test.test_date.isoformat(),
                "testItems": {
                    "height": test.height,
                    "weight": test.weight,
                    "bmi": round(test.weight / ((test.height / 100) ** 2), 1) if test.height and test.weight else None,
                    "vitalCapacity": test.vital_capacity,
                    "run50m": test.run_50m,
                    "sitAndReach": test.sit_and_reach,
                    "ropeSkipping": test.skip_rope
                },
                "totalScore": test.total_score,
                "gradeLevel": test.grade,
                "isApproved": test.is_official,
                "approvedBy": test.tester_name or "",
                "approvedTime": test.created_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for test in tests
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }

@app.post("/api/v1/physical-test/records")
async def create_physical_test_record(
    record: PhysicalTestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建体测记录"""
    try:
        new_record = physical_test_crud.create_physical_test(db, record)
        return {
            "id": new_record.id,
            "studentName": new_record.student.real_name if new_record.student else "未知学生",
            "totalScore": new_record.total_score,
            "gradeLevel": new_record.grade,
            "isApproved": new_record.is_official,
            "createdAt": new_record.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建体测记录失败: {str(e)}")

@app.get("/api/v1/physical-test/statistics")
async def get_physical_test_statistics(
    grade: Optional[str] = Query(None),
    className: Optional[str] = Query(None),
    schoolYear: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取体测统计数据"""
    try:
        statistics = physical_test_crud.get_statistics(db, grade=grade, academic_year=schoolYear)
        
        return {
            "summary": {
                "totalStudents": statistics.summary.total_students,
                "testedStudents": statistics.summary.tested_students,
                "exemptStudents": statistics.summary.exempt_students,
                "averageScore": statistics.summary.average_score,
                "excellentRate": statistics.summary.excellent_rate,
                "goodRate": statistics.summary.good_rate,
                "passRate": statistics.summary.pass_rate,
                "failRate": statistics.summary.fail_rate
            },
            "gradeDistribution": [
                {"grade": item.grade, "count": item.count}
                for item in statistics.grade_distribution
            ],
            "scoreDistribution": [
                {"range": item.range, "count": item.count}
                for item in statistics.score_distribution
            ],
            "gradeComparison": [
                {"grade": item.grade, "score": item.score}
                for item in statistics.grade_comparison
            ],
            "genderComparison": [
                {"gender": item.gender, "score": item.score}
                for item in statistics.gender_comparison
            ],
            "itemAnalysis": [
                {"item": item.item, "score": item.score}
                for item in statistics.item_analysis
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")

@app.get("/api/v1/physical-test/statistics/table")
async def get_physical_test_statistics_table(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取体测统计表格数据"""
    try:
        grades = ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"]
        table_data = []
        
        for grade in grades:
            statistics = physical_test_crud.get_statistics(db, grade=grade)
            
            table_data.append({
                "key": grade,
                "grade": grade,
                "totalStudents": statistics.summary.total_students,
                "testedStudents": statistics.summary.tested_students,
                "exemptStudents": statistics.summary.exempt_students,
                "averageScore": statistics.summary.average_score,
                "excellentRate": f"{statistics.summary.excellent_rate}%",
                "goodRate": f"{statistics.summary.good_rate}%",
                "passRate": f"{statistics.summary.pass_rate}%",
                "failRate": f"{statistics.summary.fail_rate}%"
            })
        
        return {
            "items": table_data,
            "total": len(table_data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计表格数据失败: {str(e)}")

# 文件上传接口
@app.post("/api/v1/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    upload_type: str = Query("general", description="上传类型: avatar, logo, school_image, student_photo, general"),
    current_user: User = Depends(get_current_user)
):
    """上传图片文件"""
    try:
        # 验证文件
        if not validate_image_file(file):
            raise HTTPException(
                status_code=400, 
                detail="不支持的文件格式，只允许 JPG、PNG、WEBP 格式的图片，且文件大小不能超过5MB"
            )
        
        # 保存文件
        file_info = save_uploaded_file(file, upload_type, current_user.id)
        
        return {
            "success": True,
            "message": "图片上传成功",
            "data": file_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图片上传失败: {str(e)}")

@app.post("/api/v1/upload/document")
async def upload_document(
    file: UploadFile = File(...),
    upload_type: str = Query("document", description="上传类型: document, import, export, template"),
    current_user: User = Depends(get_current_user)
):
    """上传文档文件"""
    try:
        # 验证文件
        if not validate_document_file(file):
            raise HTTPException(
                status_code=400, 
                detail="不支持的文件格式，只允许 PDF、DOC、DOCX、XLS、XLSX、TXT 格式的文档，且文件大小不能超过10MB"
            )
        
        # 保存文件
        file_info = save_uploaded_file(file, upload_type, current_user.id)
        
        return {
            "success": True,
            "message": "文档上传成功",
            "data": file_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文档上传失败: {str(e)}")

@app.post("/api/v1/upload/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """上传用户头像"""
    try:
        # 验证文件
        if not validate_image_file(file):
            raise HTTPException(
                status_code=400, 
                detail="头像只支持 JPG、PNG、WEBP 格式，且文件大小不能超过5MB"
            )
        
        # 保存文件
        file_info = save_uploaded_file(file, "avatar", current_user.id)
        
        # 更新用户头像URL（如果用户表有avatar_url字段）
        # 这里可以添加更新用户头像的逻辑
        
        return {
            "success": True,
            "message": "头像上传成功",
            "data": file_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"头像上传失败: {str(e)}")

@app.post("/api/v1/upload/student-photo/{student_id}")
async def upload_student_photo(
    student_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传学生照片"""
    try:
        # 检查权限
        from auth import has_permission, PermissionType
        if not has_permission(current_user, PermissionType.STUDENT_UPDATE):
            raise HTTPException(status_code=403, detail="权限不足")
        
        # 检查学生是否存在
        student = student_crud.get_student(db, student_id)
        if not student:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        # 验证文件
        if not validate_image_file(file):
            raise HTTPException(
                status_code=400, 
                detail="学生照片只支持 JPG、PNG、WEBP 格式，且文件大小不能超过5MB"
            )
        
        # 保存文件
        file_info = save_uploaded_file(file, "student_photo", current_user.id)
        
        # 更新学生照片URL
        student_update = StudentUpdate(photo_url=file_info["url"])
        updated_student = student_crud.update_student(db, student_id, student_update)
        
        return {
            "success": True,
            "message": "学生照片上传成功",
            "data": {
                "file_info": file_info,
                "student": {
                    "id": updated_student.id,
                    "real_name": updated_student.real_name,
                    "photo_url": updated_student.photo_url
                }
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"学生照片上传失败: {str(e)}")

@app.get("/api/v1/upload/files")
async def list_uploaded_files(
    upload_type: Optional[str] = Query(None, description="文件类型过滤"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user)
):
    """获取上传文件列表"""
    try:
        # 这里可以实现文件列表查询逻辑
        # 目前返回简单的文件夹扫描结果
        
        files = []
        upload_dir = UPLOAD_DIR
        
        if upload_type:
            upload_dir = upload_dir / upload_type
        
        if upload_dir.exists():
            for file_path in upload_dir.rglob("*"):
                if file_path.is_file():
                    stat = file_path.stat()
                    relative_path = file_path.relative_to(UPLOAD_DIR)
                    files.append({
                        "filename": file_path.name,
                        "url": f"/uploads/{relative_path.as_posix()}",
                        "size": stat.st_size,
                        "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
        
        # 分页
        start = (page - 1) * limit
        end = start + limit
        paginated_files = files[start:end]
        
        return {
            "success": True,
            "data": {
                "files": paginated_files,
                "total": len(files),
                "page": page,
                "limit": limit,
                "total_pages": (len(files) + limit - 1) // limit
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文件列表失败: {str(e)}")

# 删除上传的文件
@app.delete("/api/v1/upload/file")
async def delete_uploaded_file(
    file_url: str = Query(..., description="要删除的文件URL"),
    current_user: User = Depends(get_current_user)
):
    """删除上传的文件"""
    try:
        # 检查权限
        from auth import has_permission, PermissionType
        if not has_permission(current_user, PermissionType.SYSTEM_ADMIN):
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以删除文件")
        
        # 解析文件路径
        if not file_url.startswith("/uploads/"):
            raise HTTPException(status_code=400, detail="无效的文件URL")
        
        file_path = Path(file_url[1:])  # 移除开头的 /
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")
        
        # 删除文件
        file_path.unlink()
        
        # 如果有缩略图，也删除缩略图
        thumbnail_path = file_path.parent / f"thumb_{file_path.name}"
        if thumbnail_path.exists():
            thumbnail_path.unlink()
        
        return {
            "success": True,
            "message": "文件删除成功"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除文件失败: {str(e)}")

# 学校信息管理接口
# 调试端点 - 需要管理员权限
@app.get("/api/v1/debug/school-info")
async def debug_school_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """调试学校信息 - 需要管理员权限"""
    # 检查权限 - 只有管理员可以访问调试端点
    if current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="权限不足，只有管理员可以访问调试端点")
    
    try:
        from sqlalchemy import text
        import os
        from config import settings
        
        # 获取数据库路径信息
        db_url = settings.database_url
        current_dir = os.getcwd()
        
        # 检查表是否存在
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='schools'"))
        table_exists = result.fetchone() is not None
        
        debug_info = {
            "database_url": db_url,
            "current_directory": current_dir,
            "table_exists": table_exists,
            "columns": [],
            "sample_data": None,
            "error": None
        }
        
        if table_exists:
            # 检查表结构
            result = db.execute(text("PRAGMA table_info(schools)"))
            columns = result.fetchall()
            debug_info["columns"] = [{"name": col[1], "type": col[2]} for col in columns]
            
            # 查询示例数据
            try:
                result = db.execute(text("SELECT * FROM schools LIMIT 1"))
                row = result.fetchone()
                if row:
                    debug_info["sample_data"] = dict(zip([col["name"] for col in debug_info["columns"]], row))
            except Exception as e:
                debug_info["error"] = f"查询数据失败: {str(e)}"
        
        return debug_info
        
    except Exception as e:
        return {"error": f"调试失败: {str(e)}"}

@app.get("/api/v1/school/info")
async def get_school_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学校信息"""
    try:
        # 调试：检查数据库连接和表结构
        from sqlalchemy import text
        
        # 检查表是否存在
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='schools'"))
        table_exists = result.fetchone() is not None
        print(f"DEBUG: schools表存在: {table_exists}")
        
        if table_exists:
            # 检查表结构
            result = db.execute(text("PRAGMA table_info(schools)"))
            columns = result.fetchall()
            column_names = [col[1] for col in columns]
            print(f"DEBUG: 表字段: {column_names}")
            
            has_school_level = 'school_level' in column_names
            print(f"DEBUG: school_level字段存在: {has_school_level}")
            
            if has_school_level:
                # 使用原生SQL查询
                result = db.execute(text("SELECT id, school_name, school_level, principal, address FROM schools LIMIT 1"))
                row = result.fetchone()
                if row:
                    return {
                        "schoolName": row[1],
                        "schoolLevel": row[2] or 'primary',
                        "principal": row[3] or '',
                        "establishedYear": 1990,
                        "phone": '',
                        "email": '',
                        "address": row[4] or '',
                        "description": '',
                        "totalStudents": 0,
                        "totalTeachers": 0,
                        "campusArea": '',
                        "buildingArea": '',
                        "logoUrl": None,
                        "schoolImageUrl": None
                    }
        
        # 获取学校信息
        school = db.query(School).first()
        
        if school:
            return {
                "schoolName": school.school_name,
                "schoolLevel": school.school_level or 'primary',
                "principal": school.principal or '',
                "establishedYear": school.established_year or 1990,
                "phone": school.contact_info or '',
                "email": school.email or '',
                "address": school.address or '',
                "description": school.description or '',
                "totalStudents": school.total_students or 0,
                "totalTeachers": school.total_teachers or 0,
                "campusArea": school.campus_area or '',
                "buildingArea": school.building_area or '',
                "logoUrl": school.logo_url,
                "schoolImageUrl": school.school_image_url
            }
        else:
            # 如果没有学校信息，返回默认数据并创建一条记录
            default_school = School(
                school_name="示例小学",
                school_code="DEFAULT001",
                address="",
                contact_info="",
                logo_url=None,
                website=""
            )
            db.add(default_school)
            db.commit()
            db.refresh(default_school)
            
            return {
                "schoolName": "示例小学",
                "schoolLevel": "primary",
                "principal": "",
                "establishedYear": 1990,
                "phone": "",
                "email": "",
                "address": "",
                "description": "这是一所优秀的小学，致力于为学生提供全面的教育。",
                "totalStudents": 0,
                "totalTeachers": 0,
                "campusArea": "",
                "buildingArea": "",
                "logoUrl": None,
                "schoolImageUrl": None
            }
    except Exception as e:
        print(f"DEBUG: 获取学校信息异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取学校信息失败: {str(e)}")

@app.put("/api/v1/school/info")
async def update_school_info(
    school_info: SchoolInfoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新学校信息"""
    try:
        # 检查权限 - 只有管理员可以更新学校信息
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="权限不足，只有管理员可以更新学校信息")
        
        school = db.query(School).first()
        
        if not school:
            # 如果没有学校记录，创建一个新的
            school = School(
                school_name="示例学校",
                school_code="DEFAULT001",
                address="",
                contact_info="",
                logo_url=None,
                website=""
            )
            db.add(school)
        
        # 更新学校信息
        update_data = school_info.dict(exclude_unset=True)
        
        if 'schoolName' in update_data:
            school.school_name = update_data['schoolName']
        if 'schoolLevel' in update_data:
            # 关键修复：保存学校类型到数据库
            school.school_level = update_data['schoolLevel']
        if 'address' in update_data:
            school.address = update_data['address']
        if 'phone' in update_data:
            school.contact_info = update_data['phone']
        if 'email' in update_data:
            school.email = update_data['email']
        if 'principal' in update_data:
            school.principal = update_data['principal']
        if 'establishedYear' in update_data:
            school.established_year = update_data['establishedYear']
        if 'description' in update_data:
            school.description = update_data['description']
        if 'totalStudents' in update_data:
            school.total_students = update_data['totalStudents']
        if 'totalTeachers' in update_data:
            school.total_teachers = update_data['totalTeachers']
        if 'campusArea' in update_data:
            school.campus_area = update_data['campusArea']
        if 'buildingArea' in update_data:
            school.building_area = update_data['buildingArea']
        if 'logoUrl' in update_data:
            school.logo_url = update_data['logoUrl']
        if 'schoolImageUrl' in update_data:
            school.school_image_url = update_data['schoolImageUrl']
        if 'website' in update_data:
            school.website = update_data.get('website', '')
        
        db.commit()
        db.refresh(school)
        
        return {
            "message": "学校信息更新成功",
            "data": update_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新学校信息失败: {str(e)}")

# 学年管理路由 - V2 API

# 简单的V2测试端点
@app.get("/api/v2/test")
async def test_v2_api():
    """V2 API测试端点"""
    return {
        "message": "V2 API 工作正常",
        "version": "2.0",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/v2/academic-year/current")
async def get_current_academic_year_v2(db: Session = Depends(get_db)):
    """获取当前学年（V2 API）"""
    try:
        # 简化版本，先返回基本信息
        from datetime import datetime
        current_year = datetime.now().year
        academic_year = f"{current_year}-{current_year + 1}" if datetime.now().month >= 9 else f"{current_year - 1}-{current_year}"
        
        return {
            'success': True,
            'current_academic_year': academic_year,
            'year_name': f'{academic_year}学年',
            'source': 'generated'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'current_academic_year': '2025-2026',
            'source': 'fallback'
        }

@app.get("/api/v2/academic-year/options")
async def get_year_options_v2(db: Session = Depends(get_db)):
    """获取学年选项（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        current_year_info = service.get_current_academic_year()
        current_year = current_year_info['current_academic_year']
        options = service.generate_year_options(current_year)
        
        return {
            'success': True,
            'current_year': current_year,
            'options': options
        }
    except Exception as e:
        # 降级处理
        try:
            from academic_year_service_simple import AcademicYearService
            current_year = AcademicYearService.generate_current_year()
            service = AcademicYearService(None)  # 无数据库连接的服务
            options = service.generate_year_options(current_year)
            
            return {
                'success': False,
                'current_year': current_year,
                'options': options,
                'error': str(e)
            }
        except Exception as fallback_error:
            # 最终降级
            from datetime import datetime
            current_year = datetime.now().year
            academic_year = f"{current_year}-{current_year + 1}" if datetime.now().month >= 9 else f"{current_year - 1}-{current_year}"
            return {
                'success': False,
                'current_year': academic_year,
                'options': [
                    {'value': academic_year, 'label': f'{academic_year}学年', 'is_current': True, 'is_recommended': False}
                ],
                'error': f"原始错误: {str(e)}, 降级错误: {str(fallback_error)}"
            }

@app.put("/api/v2/academic-year/current")
async def set_current_academic_year_v2(
    year_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """设置当前学年（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        year_code = year_data.get('year_code')
        
        if not year_code:
            raise HTTPException(status_code=400, detail="缺少year_code参数")
        
        result = service.set_current_academic_year(year_code, current_user.id)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置学年失败: {str(e)}")

@app.post("/api/v2/academic-year/migrate-data")
async def migrate_existing_data_v2(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """迁移现有数据的学年信息（V2 API）"""
    try:
        # 检查管理员权限
        if current_user.role.value != "admin":
            raise HTTPException(status_code=403, detail="需要管理员权限")
        
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        result = service.migrate_existing_data()
        
        return {
            'success': result['success'],
            'message': '数据迁移完成' if result['success'] else '数据迁移失败',
            'details': {
                'classes_updated': result['classes_updated'],
                'relations_updated': result['relations_updated'],
                'physical_tests_updated': result['physical_tests_updated'],
                'errors': result['errors']
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据迁移失败: {str(e)}")

@app.get("/api/v2/academic-year/statistics")
async def get_year_statistics_v2(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取学年数据统计（V2 API）"""
    try:
        from academic_year_service_simple import AcademicYearService
        
        service = AcademicYearService(db)
        result = service.get_year_statistics()
        
        if result['success']:
            return result['data']
        else:
            raise HTTPException(status_code=500, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")

@app.get("/api/v2/academic-year/health")
async def academic_year_health_check_v2():
    """学年管理健康检查（V2 API）"""
    return {
        'status': 'healthy',
        'current_year': '2025-2026',
        'year_valid': True,
        'timestamp': datetime.now().isoformat()
    }

# 学年升级管理路由 - V2 API
@app.get("/api/v2/academic-year-promotion/analyze")
async def analyze_current_situation_v2(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """分析当前学年和学生分布情况（V2 API）"""
    try:
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
        
        from academic_year_promotion_service import AcademicYearPromotionService
        
        service = AcademicYearPromotionService(db)
        result = service.analyze_current_situation()
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=500, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

@app.post("/api/v2/academic-year-promotion/preview")
async def preview_promotion_v2(
    data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """预览升级计划（V2 API）"""
    try:
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
        
        from academic_year_promotion_service import AcademicYearPromotionService
        
        service = AcademicYearPromotionService(db)
        new_academic_year = data.get('new_academic_year')
        
        if not new_academic_year:
            raise HTTPException(status_code=400, detail="缺少new_academic_year参数")
        
        result = service.preview_promotion(new_academic_year)
        
        if result['success']:
            return result
        else:
            raise HTTPException(status_code=400, detail=result['error'])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预览失败: {str(e)}")

@app.get("/api/v2/academic-year-promotion/grade-mapping")
async def get_grade_mapping_v2():
    """获取年级升级映射规则（V2 API）"""
    try:
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
        
        from academic_year_promotion_service import AcademicYearPromotionService
        
        service = AcademicYearPromotionService(None)  # 不需要数据库连接
        
        return {
            'success': True,
            'grade_promotion_map': service.GRADE_PROMOTION_MAP,
            'grade_code_promotion_map': service.GRADE_CODE_PROMOTION_MAP
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取映射规则失败: {str(e)}")

# 重复的删除上传文件端点已移除 - 保留第一个完整实现

# 数据导出接口
@app.get("/api/v1/export/students")
async def export_students(
    format: str = Query("excel", description="导出格式: excel, csv"),
    class_id: Optional[int] = Query(None, description="班级ID过滤"),
    grade: Optional[str] = Query(None, description="年级过滤"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导出学生数据"""
    try:
        # 检查权限
        from auth import has_permission, PermissionType
        if not has_permission(current_user, PermissionType.STUDENT_EXPORT):
            raise HTTPException(status_code=403, detail="权限不足")
        
        # 获取学生数据
        students = student_crud.get_students(db, skip=0, limit=10000)  # 获取所有学生
        
        # 准备导出数据
        export_data = []
        for student in students:
            export_data.append({
                "student_no": student.student_no,
                "real_name": student.real_name,
                "gender": student.gender,
                "birth_date": student.birth_date.strftime("%Y-%m-%d") if student.birth_date else "",
                "ethnicity": student.ethnicity,
                "id_card": student.id_card,
                "phone": student.phone,
                "home_address": student.home_address,
                "created_at": student.created_at.strftime("%Y-%m-%d %H:%M:%S") if student.created_at else "",
                "updated_at": student.updated_at.strftime("%Y-%m-%d %H:%M:%S") if student.updated_at else ""
            })
        
        # 导出文件
        from utils.export_utils import exporter
        
        if format.lower() == "excel":
            filepath = exporter.export_students_to_excel(export_data)
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif format.lower() == "csv":
            filename = f"students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = exporter.export_to_csv(export_data, filename)
            media_type = "text/csv"
        else:
            raise HTTPException(status_code=400, detail="不支持的导出格式")
        
        from fastapi.responses import FileResponse
        return FileResponse(
            path=filepath,
            media_type=media_type,
            filename=Path(filepath).name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出学生数据失败: {str(e)}")

@app.get("/api/v1/export/template/students")
async def download_student_import_template(
    current_user: User = Depends(get_current_user)
):
    """下载学生导入模板"""
    try:
        # 检查权限
        from auth import has_permission, PermissionType
        if not has_permission(current_user, PermissionType.STUDENT_IMPORT):
            raise HTTPException(status_code=403, detail="权限不足")
        
        # 创建模板
        from utils.export_utils import exporter
        filepath = exporter.create_student_import_template()
        
        from fastapi.responses import FileResponse
        return FileResponse(
            path=filepath,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=Path(filepath).name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"下载模板失败: {str(e)}")

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 体育教学辅助系统 - 生产就绪FastAPI服务器")
    print("=" * 60)
    print(f"🌐 服务器地址: http://localhost:8001")
    print(f"📚 API文档: http://localhost:8001/docs")
    print(f"❤️  健康检查: http://localhost:8001/health")
    print(f"🔧 环境: {settings.environment}")
    print(f"🗄️  数据库: {settings.database_url}")
    print("")
    print("📋 支持的API端点:")
    print("  🔐 POST /api/v1/auth/login        - 用户登录")
    print("  📝 POST /api/v1/auth/register     - 用户注册")
    print("  👤 GET  /api/v1/auth/me           - 获取当前用户")
    print("  👥 GET  /api/v1/auth/users        - 获取用户列表")
    print("  🎓 GET  /api/v1/students/         - 获取学生列表")
    print("  ➕ POST /api/v1/students/         - 创建学生")
    print("  ✏️  PUT  /api/v1/students/{id}    - 更新学生")
    print("  🗑️  DELETE /api/v1/students/{id}  - 删除学生")
    print("  🧹 DELETE /api/v1/students/       - 清空所有学生（软删除）")
    print("  💀 DELETE /api/v1/students/permanent - 永久删除所有学生（物理删除）")
    print("  🏫 GET  /api/v1/classes/          - 获取班级列表")
    print("  ➕ POST /api/v1/classes/          - 创建班级")
    print("  🏃 GET  /api/v1/physical-test/records - 获取体测记录")
    print("  📊 GET  /api/v1/physical-test/statistics - 获取体测统计")
    print("")
    print("📅 学年管理API (V2):")
    print("  📅 GET  /api/v2/academic-year/current - 获取当前学年")
    print("  📋 GET  /api/v2/academic-year/options - 获取学年选项")
    print("  ✏️  PUT  /api/v2/academic-year/current - 设置当前学年")
    print("  🔄 POST /api/v2/academic-year/migrate-data - 迁移数据")
    print("  📊 GET  /api/v2/academic-year/statistics - 获取统计")
    print("  ❤️  GET  /api/v2/academic-year/health - 健康检查")
    print("  🔍 GET  /api/v2/academic-year-promotion/analyze - 分析升级")
    print("  👁️  POST /api/v2/academic-year-promotion/preview - 预览升级")
    print("  🗺️  GET  /api/v2/academic-year-promotion/grade-mapping - 年级映射")
    print("")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    uvicorn.run(
        "simple_fastapi:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning"
    )