#!/usr/bin/env python3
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
