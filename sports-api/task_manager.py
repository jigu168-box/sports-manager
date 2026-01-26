#!/usr/bin/env python3
"""
任务管理器 - 处理异步导入任务和进度跟踪
"""

import uuid
import time
import threading
from typing import Dict, Any, Optional, Callable
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict
import json
import logging

# 配置日志
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ImportStage(Enum):
    PARSING = "parsing"
    VALIDATING = "validating"
    PROCESSING_STUDENTS = "processing_students"
    CREATING_CLASSES = "creating_classes"
    BUILDING_RELATIONS = "building_relations"
    FINALIZING = "finalizing"

@dataclass
class TaskProgress:
    """任务进度信息"""
    stage: ImportStage
    stage_name: str
    current: int
    total: int
    percentage: float
    message: str
    details: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "stage": self.stage.value,
            "stage_name": self.stage_name,
            "current": self.current,
            "total": self.total,
            "percentage": self.percentage,
            "message": self.message,
            "details": self.details
        }

@dataclass
class TaskInfo:
    """任务信息"""
    task_id: str
    status: TaskStatus
    progress: Optional[TaskProgress]
    result: Optional[Dict[str, Any]]
    error: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "status": self.status.value,
            "progress": self.progress.to_dict() if self.progress else None,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }

class TaskManager:
    """任务管理器 - 单例模式"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(TaskManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.tasks: Dict[str, TaskInfo] = {}
            self.task_lock = threading.Lock()
            self.initialized = True
    
    def create_task(self, task_type: str = "import") -> str:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        
        with self.task_lock:
            self.tasks[task_id] = TaskInfo(
                task_id=task_id,
                status=TaskStatus.PENDING,
                progress=None,
                result=None,
                error=None,
                created_at=datetime.now(),
                started_at=None,
                completed_at=None
            )
        
        
        logger.info(f"📋 创建任务: {task_id}")
        return task_id
    
    def start_task(self, task_id: str):
        """开始任务"""
        with self.task_lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.RUNNING
                self.tasks[task_id].started_at = datetime.now()
                logger.info(f"🚀 开始任务: {task_id}")
    
    def update_progress(self, task_id: str, stage: ImportStage, current: int, total: int, 
                       message: str, details: Optional[str] = None):
        """更新任务进度"""
        # 计算阶段权重
        stage_weights = {
            ImportStage.PARSING: (0, 10),
            ImportStage.VALIDATING: (10, 25),
            ImportStage.PROCESSING_STUDENTS: (25, 55),
            ImportStage.CREATING_CLASSES: (55, 75),
            ImportStage.BUILDING_RELATIONS: (75, 95),
            ImportStage.FINALIZING: (95, 100)
        }
        
        stage_names = {
            ImportStage.PARSING: "📄 解析Excel数据",
            ImportStage.VALIDATING: "✅ 验证数据格式", 
            ImportStage.PROCESSING_STUDENTS: "👥 处理学生信息",
            ImportStage.CREATING_CLASSES: "🏫 创建班级",
            ImportStage.BUILDING_RELATIONS: "🔗 建立关联关系",
            ImportStage.FINALIZING: "🎉 完成导入"
        }
        
        start_pct, end_pct = stage_weights[stage]
        stage_progress = (current / total) if total > 0 else 0
        overall_percentage = start_pct + (end_pct - start_pct) * stage_progress
        
        progress = TaskProgress(
            stage=stage,
            stage_name=stage_names[stage],
            current=current,
            total=total,
            percentage=round(overall_percentage, 1),
            message=message,
            details=details
        )
        
        with self.task_lock:
            if task_id in self.tasks:
                self.tasks[task_id].progress = progress
                logger.info(f"📊 任务进度 {task_id}: {overall_percentage:.1f}% - {message}")
    
    def complete_task(self, task_id: str, result: Dict[str, Any]):
        """完成任务"""
        with self.task_lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.COMPLETED
                self.tasks[task_id].result = result
                self.tasks[task_id].completed_at = datetime.now()
                
                # 设置100%进度
                self.tasks[task_id].progress = TaskProgress(
                    stage=ImportStage.FINALIZING,
                    stage_name="🎉 导入完成",
                    current=1,
                    total=1,
                    percentage=100.0,
                    message="导入任务已完成",
                    details=f"成功导入 {result.get('success', 0)} 个学生"
                )
                
                logger.info(f"✅ 任务完成: {task_id}")
    
    def fail_task(self, task_id: str, error: str):
        """任务失败"""
        with self.task_lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.FAILED
                self.tasks[task_id].error = error
                self.tasks[task_id].completed_at = datetime.now()
                logger.error(f"❌ 任务失败: {task_id} - {error}")
    
    def get_task(self, task_id: str) -> Optional[TaskInfo]:
        """获取任务信息"""
        with self.task_lock:
            return self.tasks.get(task_id)
    
    def get_task_dict(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务信息字典格式"""
        task = self.get_task(task_id)
        return task.to_dict() if task else None
    
    def cleanup_old_tasks(self, max_age_hours: int = 24):
        """清理旧任务"""
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        
        with self.task_lock:
            to_remove = []
            for task_id, task in self.tasks.items():
                if task.created_at.timestamp() < cutoff_time:
                    to_remove.append(task_id)
            
            for task_id in to_remove:
                del self.tasks[task_id]
                logger.info(f"🗑️  清理旧任务: {task_id}")
    
    def list_tasks(self) -> Dict[str, Dict[str, Any]]:
        """列出所有任务"""
        with self.task_lock:
            return {task_id: task.to_dict() for task_id, task in self.tasks.items()}

# 全局任务管理器实例
task_manager = TaskManager()

def run_async_task(task_func: Callable, task_id: str, *args, **kwargs):
    """在新线程中运行异步任务"""
    def wrapper():
        try:
            task_manager.start_task(task_id)
            result = task_func(task_id, *args, **kwargs)
            task_manager.complete_task(task_id, result)
        except Exception as e:
            error_msg = f"任务执行失败: {str(e)}"
            task_manager.fail_task(task_id, error_msg)
            logger.error(f"❌ 异步任务异常: {error_msg}")
            import traceback
            traceback.print_exc()
    
    thread = threading.Thread(target=wrapper, daemon=True)
    thread.start()
    return thread

# 便捷函数
def create_import_task() -> str:
    """创建导入任务"""
    return task_manager.create_task("import")

def get_task_status(task_id: str) -> Optional[Dict[str, Any]]:
    """获取任务状态"""
    return task_manager.get_task_dict(task_id)

def update_import_progress(task_id: str, stage: ImportStage, current: int, total: int, 
                          message: str, details: Optional[str] = None):
    """更新导入进度"""
    task_manager.update_progress(task_id, stage, current, total, message, details)