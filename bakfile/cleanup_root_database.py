#!/usr/bin/env python3
"""
清理根目录的旧数据库文件
确保只使用sports-api目录下的数据库
"""

import os
import shutil
from pathlib import Path

def cleanup_root_database():
    """清理根目录的sports_teaching.db文件"""
    
    root_db = Path("./sports_teaching.db")
    backend_db = Path("./sports-api/sports_teaching.db")
    
    print("=" * 60)
    print("🧹 清理根目录数据库")
    print("=" * 60)
    
    # 检查根目录是否存在数据库
    if root_db.exists():
        print(f"\n⚠️  发现根目录数据库: {root_db}")
        print(f"   文件大小: {root_db.stat().st_size / 1024:.2f} KB")
        
        # 检查后端数据库是否存在
        if backend_db.exists():
            print(f"\n✅ 后端数据库已存在: {backend_db}")
            print(f"   文件大小: {backend_db.stat().st_size / 1024:.2f} KB")
            
            # 备份根目录的数据库
            backup_path = Path("./sports_teaching.db.backup")
            shutil.copy2(root_db, backup_path)
            print(f"\n💾 已备份根目录数据库到: {backup_path}")
            
            # 删除根目录的数据库
            root_db.unlink()
            print(f"🗑️  已删除根目录数据库: {root_db}")
            
            print("\n✅ 清理完成！")
            print(f"   现在使用的数据库: {backend_db}")
            
        else:
            print(f"\n❌ 后端数据库不存在: {backend_db}")
            print("   请先确保后端数据库存在，再进行清理")
            return False
    else:
        print(f"\n✅ 根目录没有数据库文件，无需清理")
        if backend_db.exists():
            print(f"   使用的数据库: {backend_db}")
        else:
            print(f"   ⚠️  警告：后端数据库也不存在！")
            return False
    
    print("\n" + "=" * 60)
    return True

if __name__ == "__main__":
    cleanup_root_database()
