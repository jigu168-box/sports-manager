#!/usr/bin/env python3
"""
简化版服务器测试
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="简化版测试API")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "简化版测试API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

# 测试V2路由
@app.get("/api/v2/academic-year/health")
async def v2_health():
    return {"status": "healthy", "api": "v2"}

@app.get("/api/v2/academic-year/current")
async def v2_current():
    return {
        "success": True,
        "current_academic_year": "2025-2026",
        "year_name": "2025-2026学年",
        "source": "test"
    }

@app.get("/api/v2/academic-year/options")
async def v2_options():
    return {
        "success": True,
        "current_year": "2025-2026",
        "options": [
            {
                "value": "2024-2025",
                "label": "2024-2025学年",
                "is_current": False,
                "is_recommended": False
            },
            {
                "value": "2025-2026", 
                "label": "2025-2026学年",
                "is_current": True,
                "is_recommended": False
            },
            {
                "value": "2026-2027",
                "label": "2026-2027学年", 
                "is_current": False,
                "is_recommended": True
            }
        ]
    }

@app.put("/api/v2/academic-year/current")
async def v2_set_current():
    return {
        "success": True,
        "message": "学年设置成功",
        "current_academic_year": "2025-2026"
    }

@app.get("/api/v2/academic-year/statistics")
async def v2_statistics():
    return {
        "success": True,
        "tables_status": {
            "classes": {
                "exists": True,
                "total_records": 10,
                "empty_year_records": 0,
                "data_quality": 1.0
            },
            "students": {
                "exists": True,
                "total_records": 100,
                "empty_year_records": 0,
                "data_quality": 1.0
            }
        }
    }

@app.post("/api/v2/academic-year/migrate-data")
async def v2_migrate():
    return {
        "success": True,
        "message": "数据迁移完成",
        "details": {
            "classes_updated": 0,
            "relations_updated": 0,
            "physical_tests_updated": 0,
            "errors": []
        }
    }

if __name__ == "__main__":
    print("🚀 启动简化版测试服务器...")
    uvicorn.run(
        "simple_server_test:app",
        host="0.0.0.0",
        port=8004,  # 使用不同的端口
        reload=False
    )