"""
异步处理中间件
提供异步任务处理和进度反馈功能
"""
import asyncio
import uuid
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime, timedelta
from enum import Enum
import logging
import json
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskProgress:
    """任务进度信息"""
    
    def __init__(self, task_id: str, total_steps: int = 100):
        self.task_id = task_id
        self.total_steps = total_steps
        self.current_step = 0
        self.status = TaskStatus.PENDING
        self.message = ""
        self.result = None
        self.error = None
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.completed_at = None
    
    def update(self, step: int = None, message: str = "", status: TaskStatus = None):
        """更新进度"""
        if step is not None:
            self.current_step = min(step, self.total_steps)
        
        if message:
            self.message = message
        
        if status:
            self.status = status
            if status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
                self.completed_at = datetime.now()
        
        self.updated_at = datetime.now()
    
    @property
    def progress_percentage(self) -> float:
        """进度百分比"""
        if self.total_steps == 0:
            return 0.0
        return (self.current_step / self.total_steps) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "task_id": self.task_id,
            "status": self.status.value,
            "progress": {
                "current_step": self.current_step,
                "total_steps": self.total_steps,
                "percentage": self.progress_percentage
            },
            "message": self.message,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }


class AsyncTaskManager:
    """异步任务管理器"""
    
    def __init__(self, max_workers: int = 4):
        self.tasks: Dict[str, TaskProgress] = {}
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.cleanup_interval = 3600  # 1小时清理一次
        self.task_retention = 86400  # 保留24小时
        self._cleanup_timer = None
        self._start_cleanup_timer()
    
    def create_task(self, 
                   func: Callable, 
                   *args, 
                   total_steps: int = 100,
                   task_name: str = "",
                   **kwargs) -> str:
        """创建异步任务"""
        task_id = str(uuid.uuid4())
        progress = TaskProgress(task_id, total_steps)
        progress.message = f"创建任务: {task_name or func.__name__}"
        
        self.tasks[task_id] = progress
        
        # 提交任务到线程池
        future = self.executor.submit(self._execute_task, task_id, func, *args, **kwargs)
        
        logger.info(f"Created async task {task_id}: {task_name or func.__name__}")
        return task_id
    
    def _execute_task(self, task_id: str, func: Callable, *args, **kwargs):
        """执行任务"""
        progress = self.tasks.get(task_id)
        if not progress:
            return
        
        try:
            progress.update(status=TaskStatus.RUNNING, message="任务开始执行")
            
            # 如果函数支持进度回调，传入回调函数
            if 'progress_callback' in func.__code__.co_varnames:
                kwargs['progress_callback'] = lambda step, msg="": progress.update(step, msg)
            
            # 执行任务
            result = func(*args, **kwargs)
            
            progress.result = result
            progress.update(
                step=progress.total_steps,
                status=TaskStatus.COMPLETED,
                message="任务执行完成"
            )
            
            logger.info(f"Task {task_id} completed successfully")
            
        except Exception as e:
            progress.error = str(e)
            progress.update(
                status=TaskStatus.FAILED,
                message=f"任务执行失败: {str(e)}"
            )
            logger.error(f"Task {task_id} failed: {e}")
    
    def get_task_progress(self, task_id: str) -> Optional[TaskProgress]:
        """获取任务进度"""
        return self.tasks.get(task_id)
    
    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        progress = self.tasks.get(task_id)
        if not progress:
            return False
        
        if progress.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            return False
        
        progress.update(status=TaskStatus.CANCELLED, message="任务已取消")
        logger.info(f"Task {task_id} cancelled")
        return True
    
    def list_tasks(self, status_filter: Optional[TaskStatus] = None) -> List[Dict[str, Any]]:
        """列出任务"""
        tasks = []
        for progress in self.tasks.values():
            if status_filter is None or progress.status == status_filter:
                tasks.append(progress.to_dict())
        
        return sorted(tasks, key=lambda x: x['created_at'], reverse=True)
    
    def cleanup_old_tasks(self):
        """清理旧任务"""
        cutoff_time = datetime.now() - timedelta(seconds=self.task_retention)
        tasks_to_remove = []
        
        for task_id, progress in self.tasks.items():
            if (progress.completed_at and progress.completed_at < cutoff_time) or \
               (progress.created_at < cutoff_time and 
                progress.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]):
                tasks_to_remove.append(task_id)
        
        for task_id in tasks_to_remove:
            del self.tasks[task_id]
            logger.debug(f"Cleaned up old task: {task_id}")
        
        if tasks_to_remove:
            logger.info(f"Cleaned up {len(tasks_to_remove)} old tasks")
    
    def _start_cleanup_timer(self):
        """启动清理定时器"""
        def cleanup_worker():
            while True:
                try:
                    self.cleanup_old_tasks()
                except Exception as e:
                    logger.error(f"Error during task cleanup: {e}")
                
                # 等待下次清理
                threading.Event().wait(self.cleanup_interval)
        
        cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
        cleanup_thread.start()


# 全局任务管理器实例
task_manager = AsyncTaskManager()


def async_task(total_steps: int = 100, task_name: str = ""):
    """异步任务装饰器"""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            return task_manager.create_task(
                func, *args, 
                total_steps=total_steps,
                task_name=task_name or func.__name__,
                **kwargs
            )
        
        wrapper.original_func = func
        return wrapper
    return decorator


# 批量处理工具函数
def batch_process(items: List[Any], 
                 process_func: Callable,
                 batch_size: int = 100,
                 progress_callback: Optional[Callable] = None) -> List[Any]:
    """批量处理数据"""
    results = []
    total_items = len(items)
    
    for i in range(0, total_items, batch_size):
        batch = items[i:i + batch_size]
        
        # 处理批次
        batch_results = []
        for item in batch:
            try:
                result = process_func(item)
                batch_results.append(result)
            except Exception as e:
                logger.error(f"Error processing item {item}: {e}")
                batch_results.append(None)
        
        results.extend(batch_results)
        
        # 更新进度
        if progress_callback:
            progress = min(i + batch_size, total_items)
            progress_callback(progress, f"已处理 {progress}/{total_items} 项")
    
    return results


# 数据导入异步处理示例
@async_task(total_steps=100, task_name="数据导入")
def async_import_data(data: List[Dict[str, Any]], 
                     import_func: Callable,
                     progress_callback: Optional[Callable] = None):
    """异步数据导入"""
    def process_item(item):
        return import_func(item)
    
    return batch_process(data, process_item, progress_callback=progress_callback)


# 数据导出异步处理示例
@async_task(total_steps=100, task_name="数据导出")
def async_export_data(query_func: Callable,
                     export_func: Callable,
                     filters: Dict[str, Any] = None,
                     progress_callback: Optional[Callable] = None):
    """异步数据导出"""
    if progress_callback:
        progress_callback(10, "开始查询数据")
    
    # 查询数据
    data = query_func(filters or {})
    
    if progress_callback:
        progress_callback(50, f"查询完成，共 {len(data)} 条记录")
    
    # 导出数据
    result = export_func(data)
    
    if progress_callback:
        progress_callback(100, "导出完成")
    
    return result