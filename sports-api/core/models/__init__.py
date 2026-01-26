"""
Models package - 数据模型
提供模块化导入入口

Usage:
    # 新方式（推荐）
    from core.models import User, Student, Class
    
    # 旧方式（兼容）
    from models import User, Student, Class
"""
import sys
import os

# 确保父目录在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# 从根目录原文件re-export所有模型
from models import *
from models_sports_meet import *
from models_national_standards import *
