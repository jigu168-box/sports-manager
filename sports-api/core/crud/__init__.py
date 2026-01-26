"""
CRUD package - 数据库操作
提供模块化导入入口

Usage:
    # 新方式（推荐）
    from core.crud import user_crud, student_crud
    
    # 旧方式（兼容）
    from crud import user_crud, student_crud
"""
import sys
import os

# 确保父目录在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# 从根目录原文件re-export所有CRUD
from crud import *
from crud_sports_meet import *
