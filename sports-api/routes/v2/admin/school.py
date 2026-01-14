# 体育教学辅助网站 - 学校信息管理API路由 v2
# 管理员专用的学校信息管理功能

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from auth import get_current_user_from_token

# 创建路由器
router = APIRouter()

# 学校信息更新模型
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
    website: Optional[str] = None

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
async def get_school_info(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学校信息"""
    try:
        from sqlalchemy import text
        from models import School
        
        # 检查表是否存在
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='schools'"))
        table_exists = result.fetchone() is not None
        
        if table_exists:
            # 检查表结构
            result = db.execute(text("PRAGMA table_info(schools)"))
            columns = result.fetchall()
            column_names = [col[1] for col in columns]
            
            has_school_level = 'school_level' in column_names
            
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
                "schoolLevel": getattr(school, 'school_level', 'primary') or 'primary',
                "principal": getattr(school, 'principal', '') or '',
                "establishedYear": getattr(school, 'established_year', 1990) or 1990,
                "phone": getattr(school, 'contact_info', '') or '',
                "email": getattr(school, 'email', '') or '',
                "address": school.address or '',
                "description": getattr(school, 'description', '') or '',
                "totalStudents": getattr(school, 'total_students', 0) or 0,
                "totalTeachers": getattr(school, 'total_teachers', 0) or 0,
                "campusArea": getattr(school, 'campus_area', '') or '',
                "buildingArea": getattr(school, 'building_area', '') or '',
                "logoUrl": school.logo_url,
                "schoolImageUrl": getattr(school, 'school_image_url', None)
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
        print(f"获取学校信息异常: {e}")
        raise HTTPException(status_code=500, detail=f"获取学校信息失败: {str(e)}")

@router.put("/info")
async def update_school_info(
    school_info: SchoolInfoUpdate,
    admin_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """更新学校信息（管理员专用）"""
    try:
        from models import School
        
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
            school.school_level = update_data['schoolLevel']
        if 'address' in update_data:
            school.address = update_data['address']
        if 'phone' in update_data:
            school.contact_info = update_data['phone']
        if 'email' in update_data:
            if hasattr(school, 'email'):
                school.email = update_data['email']
        if 'principal' in update_data:
            if hasattr(school, 'principal'):
                school.principal = update_data['principal']
        if 'establishedYear' in update_data:
            if hasattr(school, 'established_year'):
                school.established_year = update_data['establishedYear']
        if 'description' in update_data:
            if hasattr(school, 'description'):
                school.description = update_data['description']
        if 'totalStudents' in update_data:
            if hasattr(school, 'total_students'):
                school.total_students = update_data['totalStudents']
        if 'totalTeachers' in update_data:
            if hasattr(school, 'total_teachers'):
                school.total_teachers = update_data['totalTeachers']
        if 'campusArea' in update_data:
            if hasattr(school, 'campus_area'):
                school.campus_area = update_data['campusArea']
        if 'buildingArea' in update_data:
            if hasattr(school, 'building_area'):
                school.building_area = update_data['buildingArea']
        if 'logoUrl' in update_data:
            school.logo_url = update_data['logoUrl']
        if 'schoolImageUrl' in update_data:
            if hasattr(school, 'school_image_url'):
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
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新学校信息失败: {str(e)}")
