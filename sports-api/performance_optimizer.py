#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
V2系统性能优化器
Performance Optimizer for V2 System

实现数据库连接池优化、缓存机制、异步处理等性能优化
"""

import os
import sys
import sqlite3
import time
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import json

class V2PerformanceOptimizer:
    """V2系统性能优化器"""
    
    def __init__(self):
        self.db_path = "sports_teaching.db"
        self.optimization_results = {}
        
    def optimize_database_structure(self) -> Dict[str, Any]:
        """优化数据库结构 - 添加索引"""
        print("🗄️ 优化数据库结构...")
        
        results = {
            "category": "数据库结构优化",
            "indexes_created": [],
            "errors": []
        }
        
        # 需要创建的索引
        indexes = [
            ("idx_students_status", "CREATE INDEX IF NOT EXISTS idx_students_status ON students(status)"),
            ("idx_students_class_id", "CREATE INDEX IF NOT EXISTS idx_students_class_id ON students(class_id)"),
            ("idx_students_name", "CREATE INDEX IF NOT EXISTS idx_students_name ON students(name)"),
            ("idx_classes_status", "CREATE INDEX IF NOT EXISTS idx_classes_status ON classes(status)"),
            ("idx_classes_grade", "CREATE INDEX IF NOT EXISTS idx_classes_grade ON classes(grade)"),
            ("idx_users_username", "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)"),
            ("idx_users_role", "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)"),
            ("idx_physical_tests_student_id", "CREATE INDEX IF NOT EXISTS idx_physical_tests_student_id ON physical_tests(student_id)"),
            ("idx_physical_tests_test_date", "CREATE INDEX IF NOT EXISTS idx_physical_tests_test_date ON physical_tests(test_date)"),
            ("idx_academic_years_is_current", "CREATE INDEX IF NOT EXISTS idx_academic_years_is_current ON academic_years(is_current)")
        ]
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for index_name, sql in indexes:
                try:
                    cursor.execute(sql)
                    results["indexes_created"].append(index_name)
                    print(f"  ✅ 创建索引: {index_name}")
                except Exception as e:
                    error_msg = f"创建索引 {index_name} 失败: {str(e)}"
                    results["errors"].append(error_msg)
                    print(f"  ⚠️ {error_msg}")
            
            conn.commit()
            conn.close()
            
            print(f"  📊 成功创建 {len(results['indexes_created'])} 个索引")
            
        except Exception as e:
            error_msg = f"数据库连接失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def add_missing_database_fields(self) -> Dict[str, Any]:
        """添加缺失的数据库字段"""
        print("🔧 添加缺失的数据库字段...")
        
        results = {
            "category": "数据库字段修复",
            "fields_added": [],
            "errors": []
        }
        
        # 需要添加的字段
        field_additions = [
            ("physical_tests", "is_approved", "ALTER TABLE physical_tests ADD COLUMN is_approved BOOLEAN DEFAULT 0"),
            ("physical_tests", "approved_by", "ALTER TABLE physical_tests ADD COLUMN approved_by INTEGER"),
            ("physical_tests", "approved_at", "ALTER TABLE physical_tests ADD COLUMN approved_at DATETIME"),
            ("students", "created_at", "ALTER TABLE students ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"),
            ("students", "updated_at", "ALTER TABLE students ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP"),
            ("classes", "created_at", "ALTER TABLE classes ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP"),
            ("classes", "updated_at", "ALTER TABLE classes ADD COLUMN updated_at DATETIME DEFAULT CURRENT_TIMESTAMP")
        ]
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for table, field, sql in field_additions:
                try:
                    # 检查字段是否已存在
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [column[1] for column in cursor.fetchall()]
                    
                    if field not in columns:
                        cursor.execute(sql)
                        results["fields_added"].append(f"{table}.{field}")
                        print(f"  ✅ 添加字段: {table}.{field}")
                    else:
                        print(f"  ℹ️ 字段已存在: {table}.{field}")
                        
                except Exception as e:
                    error_msg = f"添加字段 {table}.{field} 失败: {str(e)}"
                    results["errors"].append(error_msg)
                    print(f"  ⚠️ {error_msg}")
            
            conn.commit()
            conn.close()
            
            print(f"  📊 成功添加 {len(results['fields_added'])} 个字段")
            
        except Exception as e:
            error_msg = f"数据库连接失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def optimize_database_connection_pool(self) -> Dict[str, Any]:
        """优化数据库连接池配置"""
        print("🔗 优化数据库连接池配置...")
        
        results = {
            "category": "数据库连接池优化",
            "optimizations": [],
            "recommendations": []
        }
        
        # 创建优化的数据库配置文件
        optimized_config = '''# 优化的数据库配置
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 优化的数据库引擎配置
def create_optimized_engine(database_url: str, debug: bool = False):
    """创建优化的数据库引擎"""
    
    # SQLite优化配置
    if database_url.startswith("sqlite"):
        engine = create_engine(
            database_url,
            echo=debug,
            pool_pre_ping=True,
            pool_recycle=300,
            poolclass=StaticPool,
            connect_args={
                "check_same_thread": False,
                "timeout": 20,
                "isolation_level": None
            },
            # SQLite性能优化
            execution_options={
                "sqlite_raw_colnames": True
            }
        )
    else:
        # PostgreSQL/MySQL优化配置
        engine = create_engine(
            database_url,
            echo=debug,
            pool_size=20,          # 连接池大小
            max_overflow=30,       # 最大溢出连接
            pool_pre_ping=True,    # 连接预检查
            pool_recycle=3600,     # 连接回收时间（1小时）
            pool_timeout=30,       # 连接超时时间
        )
    
    return engine

# 优化的会话配置
def create_optimized_session(engine):
    """创建优化的数据库会话"""
    return sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        expire_on_commit=False  # 避免延迟加载问题
    )
'''
        
        try:
            with open("sports-api/database_optimized.py", "w", encoding="utf-8") as f:
                f.write(optimized_config)
            
            results["optimizations"].append("创建优化的数据库配置文件")
            print("  ✅ 创建优化的数据库配置文件")
            
        except Exception as e:
            print(f"  ⚠️ 创建配置文件失败: {str(e)}")
        
        # 添加建议
        results["recommendations"].extend([
            "使用连接池预检查避免死连接",
            "设置合适的连接回收时间",
            "配置连接超时避免长时间等待",
            "对于SQLite使用StaticPool提高性能"
        ])
        
        return results
    
    def create_caching_system(self) -> Dict[str, Any]:
        """创建缓存系统"""
        print("💾 创建缓存系统...")
        
        results = {
            "category": "缓存系统创建",
            "components": [],
            "errors": []
        }
        
        # 创建简单的内存缓存系统
        cache_system = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单缓存系统
Simple Caching System for V2 Performance Optimization
"""

import time
import json
import hashlib
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import threading

class SimpleCache:
    """简单的内存缓存系统"""
    
    def __init__(self, default_ttl: int = 300):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.lock = threading.RLock()
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0
        }
    
    def _generate_key(self, key: str) -> str:
        """生成缓存键"""
        if isinstance(key, str):
            return hashlib.md5(key.encode()).hexdigest()
        return hashlib.md5(str(key).encode()).hexdigest()
    
    def _is_expired(self, item: Dict[str, Any]) -> bool:
        """检查缓存项是否过期"""
        if item.get("expires_at") is None:
            return False
        return datetime.now() > item["expires_at"]
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            
            if cache_key not in self.cache:
                self.stats["misses"] += 1
                return None
            
            item = self.cache[cache_key]
            
            if self._is_expired(item):
                del self.cache[cache_key]
                self.stats["misses"] += 1
                return None
            
            self.stats["hits"] += 1
            return item["value"]
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            ttl = ttl or self.default_ttl
            
            expires_at = datetime.now() + timedelta(seconds=ttl) if ttl > 0 else None
            
            self.cache[cache_key] = {
                "value": value,
                "created_at": datetime.now(),
                "expires_at": expires_at,
                "ttl": ttl
            }
            
            self.stats["sets"] += 1
    
    def delete(self, key: str) -> bool:
        """删除缓存值"""
        with self.lock:
            cache_key = self._generate_key(key)
            
            if cache_key in self.cache:
                del self.cache[cache_key]
                self.stats["deletes"] += 1
                return True
            
            return False
    
    def clear(self) -> None:
        """清空缓存"""
        with self.lock:
            self.cache.clear()
            self.stats = {
                "hits": 0,
                "misses": 0,
                "sets": 0,
                "deletes": 0
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        with self.lock:
            total_requests = self.stats["hits"] + self.stats["misses"]
            hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                **self.stats,
                "total_requests": total_requests,
                "hit_rate": round(hit_rate, 2),
                "cache_size": len(self.cache)
            }
    
    def cleanup_expired(self) -> int:
        """清理过期缓存项"""
        with self.lock:
            expired_keys = []
            
            for cache_key, item in self.cache.items():
                if self._is_expired(item):
                    expired_keys.append(cache_key)
            
            for key in expired_keys:
                del self.cache[key]
            
            return len(expired_keys)

# 全局缓存实例
cache = SimpleCache(default_ttl=300)  # 5分钟默认TTL

# 缓存装饰器
def cached(ttl: int = 300, key_prefix: str = ""):
    """缓存装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{key_prefix}:{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
            
            # 尝试从缓存获取
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

# API响应缓存中间件
class CacheMiddleware:
    """API响应缓存中间件"""
    
    def __init__(self, default_ttl: int = 60):
        self.default_ttl = default_ttl
        self.cacheable_methods = {"GET"}
        self.cache_headers = {
            "Cache-Control": f"public, max-age={default_ttl}",
            "X-Cache": "HIT"
        }
    
    def should_cache(self, request) -> bool:
        """判断请求是否应该缓存"""
        return (
            request.method in self.cacheable_methods and
            not any(param in str(request.url) for param in ["admin", "auth", "login"])
        )
    
    def generate_cache_key(self, request) -> str:
        """生成请求缓存键"""
        return f"api_response:{request.method}:{request.url}"
    
    async def __call__(self, request, call_next):
        """中间件处理函数"""
        if not self.should_cache(request):
            return await call_next(request)
        
        cache_key = self.generate_cache_key(request)
        
        # 尝试从缓存获取响应
        cached_response = cache.get(cache_key)
        if cached_response:
            from fastapi.responses import JSONResponse
            response = JSONResponse(content=cached_response["content"])
            response.headers.update(self.cache_headers)
            return response
        
        # 执行请求
        response = await call_next(request)
        
        # 缓存成功响应
        if response.status_code == 200:
            try:
                # 读取响应内容
                body = b""
                async for chunk in response.body_iterator:
                    body += chunk
                
                # 解析JSON内容
                content = json.loads(body.decode())
                
                # 缓存响应
                cache.set(cache_key, {"content": content}, self.default_ttl)
                
                # 重新创建响应
                from fastapi.responses import JSONResponse
                new_response = JSONResponse(content=content)
                new_response.headers.update(response.headers)
                new_response.headers["X-Cache"] = "MISS"
                
                return new_response
                
            except Exception:
                # 如果缓存失败，返回原响应
                pass
        
        return response
'''
        
        try:
            with open("sports-api/cache_system.py", "w", encoding="utf-8") as f:
                f.write(cache_system)
            
            results["components"].append("简单内存缓存系统")
            print("  ✅ 创建简单内存缓存系统")
            
        except Exception as e:
            error_msg = f"创建缓存系统失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def create_async_processing_system(self) -> Dict[str, Any]:
        """创建异步处理系统"""
        print("⚡ 创建异步处理系统...")
        
        results = {
            "category": "异步处理系统",
            "components": [],
            "errors": []
        }
        
        # 创建异步处理系统
        async_system = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
异步处理系统
Async Processing System for V2 Performance Optimization
"""

import asyncio
import time
from typing import Any, Callable, Dict, List, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading
import queue
import json

class AsyncTaskManager:
    """异步任务管理器"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.task_queue = queue.Queue()
        self.lock = threading.RLock()
        self.stats = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "pending_tasks": 0
        }
    
    def submit_task(self, task_id: str, func: Callable, *args, **kwargs) -> str:
        """提交异步任务"""
        with self.lock:
            task_info = {
                "id": task_id,
                "function": func.__name__,
                "status": "pending",
                "created_at": datetime.now(),
                "started_at": None,
                "completed_at": None,
                "result": None,
                "error": None,
                "progress": 0
            }
            
            self.tasks[task_id] = task_info
            self.stats["total_tasks"] += 1
            self.stats["pending_tasks"] += 1
            
            # 提交到线程池
            future = self.executor.submit(self._execute_task, task_id, func, *args, **kwargs)
            task_info["future"] = future
            
            return task_id
    
    def _execute_task(self, task_id: str, func: Callable, *args, **kwargs) -> Any:
        """执行任务"""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id]["status"] = "running"
                self.tasks[task_id]["started_at"] = datetime.now()
                self.stats["pending_tasks"] -= 1
        
        try:
            # 执行任务
            result = func(*args, **kwargs)
            
            with self.lock:
                if task_id in self.tasks:
                    self.tasks[task_id]["status"] = "completed"
                    self.tasks[task_id]["completed_at"] = datetime.now()
                    self.tasks[task_id]["result"] = result
                    self.tasks[task_id]["progress"] = 100
                    self.stats["completed_tasks"] += 1
            
            return result
            
        except Exception as e:
            with self.lock:
                if task_id in self.tasks:
                    self.tasks[task_id]["status"] = "failed"
                    self.tasks[task_id]["completed_at"] = datetime.now()
                    self.tasks[task_id]["error"] = str(e)
                    self.stats["failed_tasks"] += 1
            
            raise e
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务状态"""
        with self.lock:
            if task_id not in self.tasks:
                return None
            
            task = self.tasks[task_id].copy()
            
            # 移除不需要序列化的字段
            if "future" in task:
                del task["future"]
            
            # 格式化时间
            for time_field in ["created_at", "started_at", "completed_at"]:
                if task.get(time_field):
                    task[time_field] = task[time_field].isoformat()
            
            return task
    
    def get_all_tasks(self) -> List[Dict[str, Any]]:
        """获取所有任务状态"""
        with self.lock:
            return [self.get_task_status(task_id) for task_id in self.tasks.keys()]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        with self.lock:
            return self.stats.copy()
    
    def cleanup_completed_tasks(self, max_age_hours: int = 24) -> int:
        """清理已完成的任务"""
        with self.lock:
            current_time = datetime.now()
            tasks_to_remove = []
            
            for task_id, task in self.tasks.items():
                if task["status"] in ["completed", "failed"]:
                    if task.get("completed_at"):
                        age = current_time - task["completed_at"]
                        if age.total_seconds() > max_age_hours * 3600:
                            tasks_to_remove.append(task_id)
            
            for task_id in tasks_to_remove:
                del self.tasks[task_id]
            
            return len(tasks_to_remove)

# 全局任务管理器
task_manager = AsyncTaskManager(max_workers=4)

# 异步装饰器
def async_task(task_id_prefix: str = "task"):
    """异步任务装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            import uuid
            task_id = f"{task_id_prefix}_{uuid.uuid4().hex[:8]}"
            return task_manager.submit_task(task_id, func, *args, **kwargs)
        return wrapper
    return decorator

# 批量处理器
class BatchProcessor:
    """批量处理器"""
    
    def __init__(self, batch_size: int = 100, max_wait_time: int = 5):
        self.batch_size = batch_size
        self.max_wait_time = max_wait_time
        self.batch_queue = queue.Queue()
        self.processing = False
        self.lock = threading.RLock()
    
    def add_item(self, item: Any) -> None:
        """添加项目到批量处理队列"""
        self.batch_queue.put(item)
        
        if not self.processing:
            self._start_batch_processing()
    
    def _start_batch_processing(self) -> None:
        """开始批量处理"""
        with self.lock:
            if self.processing:
                return
            
            self.processing = True
            
            def process_batch():
                try:
                    batch = []
                    start_time = time.time()
                    
                    while len(batch) < self.batch_size and (time.time() - start_time) < self.max_wait_time:
                        try:
                            item = self.batch_queue.get(timeout=1)
                            batch.append(item)
                        except queue.Empty:
                            continue
                    
                    if batch:
                        self._process_batch(batch)
                
                finally:
                    with self.lock:
                        self.processing = False
            
            # 在后台线程中处理批量
            threading.Thread(target=process_batch, daemon=True).start()
    
    def _process_batch(self, batch: List[Any]) -> None:
        """处理批量数据"""
        # 子类需要实现这个方法
        pass

# 进度跟踪器
class ProgressTracker:
    """进度跟踪器"""
    
    def __init__(self, total: int, task_id: str):
        self.total = total
        self.current = 0
        self.task_id = task_id
        self.start_time = time.time()
    
    def update(self, increment: int = 1) -> None:
        """更新进度"""
        self.current += increment
        progress = min(100, (self.current / self.total) * 100)
        
        # 更新任务进度
        with task_manager.lock:
            if self.task_id in task_manager.tasks:
                task_manager.tasks[self.task_id]["progress"] = progress
    
    def get_eta(self) -> Optional[float]:
        """获取预计完成时间"""
        if self.current == 0:
            return None
        
        elapsed = time.time() - self.start_time
        rate = self.current / elapsed
        remaining = self.total - self.current
        
        return remaining / rate if rate > 0 else None
'''
        
        try:
            with open("sports-api/async_processing.py", "w", encoding="utf-8") as f:
                f.write(async_system)
            
            results["components"].append("异步任务管理器")
            print("  ✅ 创建异步任务管理器")
            
        except Exception as e:
            error_msg = f"创建异步处理系统失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def optimize_fastapi_configuration(self) -> Dict[str, Any]:
        """优化FastAPI配置"""
        print("🚀 优化FastAPI配置...")
        
        results = {
            "category": "FastAPI配置优化",
            "optimizations": [],
            "errors": []
        }
        
        # 创建优化的FastAPI配置
        optimized_main = '''"""
体育教学辅助网站 - 优化的主应用入口
Performance Optimized Version
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import time

from config import settings
from database import engine, Base, get_db
from routes import auth, users, students, classes
from routes.v2.main import v2_router

# 导入性能优化组件
try:
    from cache_system import CacheMiddleware, cache
    from async_processing import task_manager
    PERFORMANCE_FEATURES_AVAILABLE = True
except ImportError:
    PERFORMANCE_FEATURES_AVAILABLE = False
    print("⚠️ 性能优化组件未找到，使用基础配置")

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("应用启动中...")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")
    
    # 创建上传目录
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    logger.info("目录创建完成")
    
    # 初始化缓存系统
    if PERFORMANCE_FEATURES_AVAILABLE:
        logger.info("性能优化功能已启用")
    
    yield
    
    # 关闭时执行
    logger.info("应用关闭中...")
    
    # 清理任务管理器
    if PERFORMANCE_FEATURES_AVAILABLE:
        task_manager.cleanup_completed_tasks()

# 创建FastAPI应用 - 性能优化配置
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="体育教学辅助系统API - 性能优化版",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
    # 性能优化配置
    generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}" if route.tags else route.name,
)

# 性能优化中间件

# 1. GZip压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 2. 缓存中间件
if PERFORMANCE_FEATURES_AVAILABLE:
    app.add_middleware(CacheMiddleware, default_ttl=60)

# 3. 信任主机中间件
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=settings.allowed_hosts
)

# 4. CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# 5. 性能监控中间件
@app.middleware("http")
async def performance_monitoring_middleware(request: Request, call_next):
    start_time = time.time()
    
    # 记录请求开始
    if settings.debug:
        logger.info(f"请求开始: {request.method} {request.url}")
    
    response = await call_next(request)
    
    # 计算处理时间
    process_time = time.time() - start_time
    
    # 添加性能头
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Timestamp"] = str(int(time.time()))
    
    # 记录慢请求
    if process_time > 1.0:  # 超过1秒的请求
        logger.warning(
            f"慢请求: {request.method} {request.url} - "
            f"耗时: {process_time:.4f}s"
        )
    elif settings.debug:
        logger.info(
            f"请求完成: {request.method} {request.url} - "
            f"状态码: {response.status_code} - "
            f"耗时: {process_time:.4f}s"
        )
    
    return response

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"全局异常: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "内部服务器错误",
            "message": "服务暂时不可用，请稍后重试" if not settings.debug else str(exc),
            "timestamp": int(time.time())
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": int(time.time())
        }
    )

# 静态文件服务
if os.path.exists(settings.upload_dir):
    app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["v1-认证"])
app.include_router(users.router, prefix="/api/v1/users", tags=["v1-用户管理"])
app.include_router(students.router, prefix="/api/v1/students", tags=["v1-学生管理"])
app.include_router(classes.router, prefix="/api/v1/classes", tags=["v1-班级管理"])
app.include_router(v2_router)

# 性能监控端点
@app.get("/performance/stats")
async def performance_stats():
    """性能统计"""
    stats = {}
    
    if PERFORMANCE_FEATURES_AVAILABLE:
        stats["cache"] = cache.get_stats()
        stats["tasks"] = task_manager.get_stats()
    
    stats["system"] = {
        "version": settings.app_version,
        "environment": settings.environment,
        "debug": settings.debug,
        "performance_features": PERFORMANCE_FEATURES_AVAILABLE
    }
    
    return stats

# 健康检查端点 - 优化版
@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查数据库连接
        db = next(get_db())
        start_time = time.time()
        db.execute("SELECT 1")
        db_time = time.time() - start_time
        db.close()
        
        health_data = {
            "status": "healthy",
            "version": settings.app_version,
            "environment": settings.environment,
            "timestamp": time.time(),
            "database": {
                "status": "connected",
                "response_time": round(db_time * 1000, 2)  # 毫秒
            }
        }
        
        # 添加性能统计
        if PERFORMANCE_FEATURES_AVAILABLE:
            health_data["performance"] = {
                "cache_enabled": True,
                "async_processing": True,
                "cache_stats": cache.get_stats()
            }
        
        return health_data
        
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=503, detail="服务不可用")

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "体育教学辅助系统API - 性能优化版",
        "version": settings.app_version,
        "performance_optimized": PERFORMANCE_FEATURES_AVAILABLE,
        "docs": "/docs" if settings.debug else "文档已在生产环境中禁用"
    }

if __name__ == "__main__":
    # 性能优化的启动配置
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,  # 使用8002端口避免冲突
        reload=settings.debug,
        workers=1 if settings.debug else 4,
        log_level=settings.log_level.lower(),
        # 性能优化配置
        loop="uvloop" if not settings.debug else "asyncio",
        http="httptools" if not settings.debug else "h11",
        access_log=settings.debug,
        use_colors=True
    )
'''
        
        try:
            with open("sports-api/main_optimized.py", "w", encoding="utf-8") as f:
                f.write(optimized_main)
            
            results["optimizations"].append("创建优化的FastAPI主应用")
            print("  ✅ 创建优化的FastAPI主应用")
            
        except Exception as e:
            error_msg = f"创建优化配置失败: {str(e)}"
            results["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
        
        return results
    
    def run_optimization(self) -> Dict[str, Any]:
        """运行所有性能优化"""
        print("🚀 开始V2系统性能优化")
        print("=" * 80)
        
        start_time = time.time()
        
        # 执行各项优化
        optimization_results = {}
        
        # 1. 数据库结构优化
        optimization_results["database_structure"] = self.optimize_database_structure()
        
        # 2. 添加缺失字段
        optimization_results["database_fields"] = self.add_missing_database_fields()
        
        # 3. 数据库连接池优化
        optimization_results["connection_pool"] = self.optimize_database_connection_pool()
        
        # 4. 创建缓存系统
        optimization_results["caching_system"] = self.create_caching_system()
        
        # 5. 创建异步处理系统
        optimization_results["async_processing"] = self.create_async_processing_system()
        
        # 6. FastAPI配置优化
        optimization_results["fastapi_config"] = self.optimize_fastapi_configuration()
        
        # 生成优化报告
        end_time = time.time()
        duration = end_time - start_time
        
        report = {
            "optimization_suite": "V2系统性能优化",
            "execution_time": {
                "start": datetime.fromtimestamp(start_time).isoformat(),
                "end": datetime.fromtimestamp(end_time).isoformat(),
                "duration_seconds": duration
            },
            "optimization_results": optimization_results,
            "summary": self.generate_optimization_summary(optimization_results)
        }
        
        # 保存优化报告
        self.save_optimization_report(report)
        
        # 打印摘要
        self.print_optimization_summary(report)
        
        return report
    
    def generate_optimization_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """生成优化摘要"""
        summary = {
            "total_optimizations": 0,
            "successful_optimizations": 0,
            "failed_optimizations": 0,
            "components_created": [],
            "indexes_created": 0,
            "fields_added": 0,
            "errors": []
        }
        
        for category, result in results.items():
            summary["total_optimizations"] += 1
            
            if result.get("errors"):
                summary["failed_optimizations"] += 1
                summary["errors"].extend(result["errors"])
            else:
                summary["successful_optimizations"] += 1
            
            # 统计具体成果
            if "indexes_created" in result:
                summary["indexes_created"] += len(result["indexes_created"])
            
            if "fields_added" in result:
                summary["fields_added"] += len(result["fields_added"])
            
            if "components" in result:
                summary["components_created"].extend(result["components"])
            
            if "optimizations" in result:
                summary["components_created"].extend(result["optimizations"])
        
        return summary
    
    def save_optimization_report(self, report: Dict[str, Any]):
        """保存优化报告"""
        report_file = f"v2_performance_optimization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"\n📄 性能优化报告已保存: {report_file}")
            
        except Exception as e:
            print(f"\n❌ 保存优化报告失败: {str(e)}")
    
    def print_optimization_summary(self, report: Dict[str, Any]):
        """打印优化摘要"""
        print("\n" + "=" * 80)
        print("🎯 V2系统性能优化完成")
        print("=" * 80)
        
        summary = report["summary"]
        
        print(f"📊 优化统计:")
        print(f"   总优化项目: {summary['total_optimizations']}")
        print(f"   成功优化: {summary['successful_optimizations']}")
        print(f"   失败优化: {summary['failed_optimizations']}")
        
        print(f"\n🔧 具体成果:")
        print(f"   数据库索引: {summary['indexes_created']} 个")
        print(f"   数据库字段: {summary['fields_added']} 个")
        print(f"   性能组件: {len(summary['components_created'])} 个")
        
        if summary["components_created"]:
            print(f"\n📦 创建的组件:")
            for component in summary["components_created"]:
                print(f"   ✅ {component}")
        
        if summary["errors"]:
            print(f"\n⚠️ 遇到的问题:")
            for error in summary["errors"]:
                print(f"   ❌ {error}")
        
        duration = report["execution_time"]["duration_seconds"]
        print(f"\n⏱️ 优化时间: {duration:.1f}秒")
        
        # 优化建议
        success_rate = summary["successful_optimizations"] / summary["total_optimizations"] * 100
        if success_rate >= 90:
            print(f"\n🎉 性能优化非常成功！系统性能应该有显著提升。")
        elif success_rate >= 70:
            print(f"\n✅ 性能优化基本成功，建议重启服务器以应用所有优化。")
        else:
            print(f"\n⚠️ 部分优化失败，建议检查错误信息并手动修复。")
        
        print(f"\n💡 下一步建议:")
        print(f"   1. 重启后端服务器以应用优化配置")
        print(f"   2. 运行性能测试验证优化效果")
        print(f"   3. 监控系统性能指标")

def main():
    """主函数"""
    try:
        optimizer = V2PerformanceOptimizer()
        report = optimizer.run_optimization()
        
        # 根据优化成功率决定退出码
        if "summary" in report:
            success_rate = report["summary"]["successful_optimizations"] / report["summary"]["total_optimizations"] * 100
            return 0 if success_rate >= 70 else 1
        else:
            return 1
        
    except KeyboardInterrupt:
        print("\n⏹️ 用户中断了性能优化")
        return 1
    except Exception as e:
        print(f"\n💥 性能优化异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)