"""
Schemas package - Pydantic模式
提供模块化导入入口

Usage:
    # 新方式（推荐）
    from core.schemas import UserCreate, StudentCreate
    
    # 旧方式（兼容）
    from schemas import UserCreate, StudentCreate
"""
import sys
import os

# 确保父目录在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# 从根目录原文件re-export所有模式
from schemas import *
from schemas_sports_meet import *
