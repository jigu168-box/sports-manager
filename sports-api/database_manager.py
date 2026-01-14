# 数据库管理器 - 统一数据库管理和操作
# Database Manager - Unified database management and operations

import os
import sqlite3
import shutil
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable, Tuple
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
import json

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """统一数据库管理器
    
    负责：
    - 统一数据库访问
    - 检测和合并多数据库文件
    - 数据库操作日志记录
    - 数据库路径验证
    """
    
    def __init__(self, database_path: str = "sports_teaching.db"):
        """初始化数据库管理器
        
        Args:
            database_path: 主数据库文件路径
        """
        self.database_path = database_path
        self.engine = None
        self.SessionLocal = None
        self.operation_log = []
        
        # 确保数据库目录存在
        db_dir = os.path.dirname(os.path.abspath(database_path))
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def initialize_database(self) -> bool:
        """初始化数据库，检查并修复多数据库问题
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            logger.info("开始初始化数据库管理器...")
            
            # 1. 验证单一数据库
            validation_result = self.validate_single_database()
            
            # 2. 如果发现多数据库，进行合并
            if validation_result["multiple_databases"]:
                logger.warning(f"发现多个数据库文件: {validation_result['database_files']}")
                source_paths = [f for f in validation_result["database_files"] if f != self.database_path]
                if source_paths:
                    merge_success = self.merge_databases(source_paths)
                    if not merge_success:
                        logger.error("数据库合并失败")
                        return False
            
            # 3. 创建数据库引擎
            self._create_engine()
            
            # 4. 记录初始化操作
            self._log_operation("INITIALIZE", "数据库管理器初始化完成", {
                "database_path": self.database_path,
                "multiple_databases_found": validation_result["multiple_databases"],
                "merged_databases": validation_result.get("merged_count", 0)
            })
            
            logger.info("数据库管理器初始化成功")
            return True
            
        except Exception as e:
            logger.error(f"数据库初始化失败: {str(e)}")
            return False
    
    def validate_single_database(self) -> Dict[str, Any]:
        """验证系统中只有一个数据库文件
        
        Returns:
            Dict: 验证结果
        """
        try:
            # 搜索可能的数据库文件位置
            search_paths = [
                "sports_teaching.db",
                "sports-api/sports_teaching.db", 
                "backend - 副本/sports_teaching.db",
                "./sports_teaching.db"
            ]
            
            existing_files = []
            for path in search_paths:
                if os.path.exists(path):
                    abs_path = os.path.abspath(path)
                    if abs_path not in [os.path.abspath(f) for f in existing_files]:
                        existing_files.append(path)
            
            result = {
                "multiple_databases": len(existing_files) > 1,
                "database_files": existing_files,
                "main_database_exists": os.path.exists(self.database_path),
                "validation_time": datetime.now().isoformat()
            }
            
            if result["multiple_databases"]:
                logger.warning(f"发现多个数据库文件: {existing_files}")
            else:
                logger.info("数据库文件验证通过")
            
            return result
            
        except Exception as e:
            logger.error(f"数据库验证失败: {str(e)}")
            return {
                "multiple_databases": False,
                "database_files": [],
                "main_database_exists": False,
                "error": str(e)
            }
    
    def merge_databases(self, source_paths: List[str]) -> bool:
        """合并多个数据库文件到主数据库
        
        Args:
            source_paths: 源数据库文件路径列表
            
        Returns:
            bool: 合并是否成功
        """
        try:
            logger.info(f"开始合并数据库文件: {source_paths}")
            
            # 创建备份
            if os.path.exists(self.database_path):
                backup_path = f"{self.database_path}.backup_{int(datetime.now().timestamp())}"
                shutil.copy2(self.database_path, backup_path)
                logger.info(f"已创建主数据库备份: {backup_path}")
            
            # 连接主数据库
            main_conn = sqlite3.connect(self.database_path)
            main_cursor = main_conn.cursor()
            
            merged_count = 0
            merge_details = []
            
            for source_path in source_paths:
                if not os.path.exists(source_path):
                    logger.warning(f"源数据库文件不存在: {source_path}")
                    continue
                
                try:
                    # 连接源数据库
                    source_conn = sqlite3.connect(source_path)
                    source_cursor = source_conn.cursor()
                    
                    # 获取源数据库的表列表
                    source_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = source_cursor.fetchall()
                    
                    table_merge_info = {}
                    
                    for (table_name,) in tables:
                        if table_name == 'sqlite_sequence':
                            continue
                            
                        try:
                            # 获取表结构
                            source_cursor.execute(f"PRAGMA table_info({table_name})")
                            columns = source_cursor.fetchall()
                            
                            # 检查主数据库中是否存在该表
                            main_cursor.execute(
                                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", 
                                (table_name,)
                            )
                            table_exists = main_cursor.fetchone() is not None
                            
                            if not table_exists:
                                # 复制表结构
                                source_cursor.execute(f"SELECT sql FROM sqlite_master WHERE name='{table_name}'")
                                create_sql = source_cursor.fetchone()[0]
                                main_cursor.execute(create_sql)
                                logger.info(f"创建表: {table_name}")
                            
                            # 获取源表数据
                            source_cursor.execute(f"SELECT * FROM {table_name}")
                            rows = source_cursor.fetchall()
                            
                            if rows:
                                # 获取列名
                                column_names = [col[1] for col in columns]
                                placeholders = ','.join(['?' for _ in column_names])
                                
                                # 插入数据（使用INSERT OR IGNORE避免重复）
                                insert_sql = f"INSERT OR IGNORE INTO {table_name} VALUES ({placeholders})"
                                main_cursor.executemany(insert_sql, rows)
                                
                                inserted_count = main_cursor.rowcount
                                table_merge_info[table_name] = {
                                    "total_rows": len(rows),
                                    "inserted_rows": inserted_count
                                }
                                
                                logger.info(f"表 {table_name}: 尝试插入 {len(rows)} 行，实际插入 {inserted_count} 行")
                        
                        except Exception as table_error:
                            logger.error(f"合并表 {table_name} 失败: {str(table_error)}")
                            table_merge_info[table_name] = {"error": str(table_error)}
                    
                    source_conn.close()
                    merged_count += 1
                    
                    merge_details.append({
                        "source_path": source_path,
                        "tables": table_merge_info,
                        "success": True
                    })
                    
                    # 合并成功后，重命名源文件
                    backup_source = f"{source_path}.merged_{int(datetime.now().timestamp())}"
                    os.rename(source_path, backup_source)
                    logger.info(f"源数据库已重命名为: {backup_source}")
                    
                except Exception as source_error:
                    logger.error(f"处理源数据库 {source_path} 失败: {str(source_error)}")
                    merge_details.append({
                        "source_path": source_path,
                        "error": str(source_error),
                        "success": False
                    })
            
            # 提交更改
            main_conn.commit()
            main_conn.close()
            
            # 记录合并操作
            self._log_operation("MERGE_DATABASES", "数据库合并完成", {
                "merged_count": merged_count,
                "source_paths": source_paths,
                "merge_details": merge_details
            })
            
            logger.info(f"数据库合并完成，成功合并 {merged_count} 个数据库")
            return True
            
        except Exception as e:
            logger.error(f"数据库合并失败: {str(e)}")
            return False
    
    def _create_engine(self):
        """创建数据库引擎"""
        try:
            database_url = f"sqlite:///{self.database_path}"
            self.engine = create_engine(
                database_url,
                echo=False,  # 生产环境关闭SQL日志
                pool_pre_ping=True,
                pool_recycle=300
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            # 确保数据库文件存在 - 创建一个简单的连接来触发文件创建
            if not os.path.exists(self.database_path):
                conn = sqlite3.connect(self.database_path)
                conn.close()
            
            logger.info(f"数据库引擎创建成功: {database_url}")
        except Exception as e:
            logger.error(f"创建数据库引擎失败: {str(e)}")
            raise
    
    def get_session(self) -> Session:
        """获取数据库会话
        
        Returns:
            Session: SQLAlchemy会话对象
        """
        if not self.SessionLocal:
            self._create_engine()
        return self.SessionLocal()
    
    def execute_with_logging(self, operation: str, func: Callable, *args, **kwargs) -> Any:
        """执行数据库操作并记录日志
        
        Args:
            operation: 操作名称
            func: 要执行的函数
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            Any: 函数执行结果
        """
        start_time = datetime.now()
        
        try:
            result = func(*args, **kwargs)
            
            # 记录成功操作
            self._log_operation(operation, "操作成功", {
                "duration_ms": (datetime.now() - start_time).total_seconds() * 1000,
                "args": str(args)[:200],  # 限制日志长度
                "kwargs": str(kwargs)[:200]
            })
            
            return result
            
        except Exception as e:
            # 记录失败操作
            self._log_operation(operation, f"操作失败: {str(e)}", {
                "duration_ms": (datetime.now() - start_time).total_seconds() * 1000,
                "args": str(args)[:200],
                "kwargs": str(kwargs)[:200],
                "error": str(e)
            })
            raise
    
    def _log_operation(self, operation: str, message: str, details: Dict[str, Any] = None):
        """记录数据库操作日志
        
        Args:
            operation: 操作类型
            message: 日志消息
            details: 详细信息
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "message": message,
            "details": details or {}
        }
        
        self.operation_log.append(log_entry)
        
        # 保持日志数量在合理范围内
        if len(self.operation_log) > 1000:
            self.operation_log = self.operation_log[-500:]  # 保留最近500条
        
        # 同时写入系统日志
        logger.info(f"[{operation}] {message}")
        if details:
            logger.debug(f"操作详情: {json.dumps(details, ensure_ascii=False, indent=2)}")
    
    def get_operation_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """获取操作日志
        
        Args:
            limit: 返回日志条数限制
            
        Returns:
            List[Dict]: 操作日志列表
        """
        return self.operation_log[-limit:]
    
    def get_database_info(self) -> Dict[str, Any]:
        """获取数据库信息
        
        Returns:
            Dict: 数据库信息
        """
        try:
            info = {
                "database_path": self.database_path,
                "database_exists": os.path.exists(self.database_path),
                "database_size": 0,
                "table_count": 0,
                "tables": []
            }
            
            if info["database_exists"]:
                # 获取文件大小
                info["database_size"] = os.path.getsize(self.database_path)
                
                # 获取表信息
                conn = sqlite3.connect(self.database_path)
                cursor = conn.cursor()
                
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                info["table_count"] = len(tables)
                
                for (table_name,) in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    row_count = cursor.fetchone()[0]
                    info["tables"].append({
                        "name": table_name,
                        "row_count": row_count
                    })
                
                conn.close()
            
            return info
            
        except Exception as e:
            logger.error(f"获取数据库信息失败: {str(e)}")
            return {
                "database_path": self.database_path,
                "error": str(e)
            }
    
    def health_check(self) -> Dict[str, Any]:
        """数据库健康检查
        
        Returns:
            Dict: 健康检查结果
        """
        try:
            result = {
                "healthy": True,
                "checks": {},
                "timestamp": datetime.now().isoformat()
            }
            
            # 检查数据库文件存在
            result["checks"]["file_exists"] = os.path.exists(self.database_path)
            
            # 检查数据库连接
            try:
                conn = sqlite3.connect(self.database_path)
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                conn.close()
                result["checks"]["connection"] = True
            except Exception as e:
                result["checks"]["connection"] = False
                result["checks"]["connection_error"] = str(e)
            
            # 检查多数据库情况
            validation = self.validate_single_database()
            result["checks"]["single_database"] = not validation["multiple_databases"]
            if validation["multiple_databases"]:
                result["checks"]["multiple_databases"] = validation["database_files"]
            
            # 检查引擎状态
            result["checks"]["engine_created"] = self.engine is not None
            
            # 总体健康状态
            result["healthy"] = all([
                result["checks"]["file_exists"],
                result["checks"]["connection"],
                result["checks"]["single_database"],
                result["checks"]["engine_created"]
            ])
            
            return result
            
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

# 全局数据库管理器实例
db_manager = DatabaseManager()

def get_db_manager() -> DatabaseManager:
    """获取数据库管理器实例
    
    Returns:
        DatabaseManager: 数据库管理器实例
    """
    return db_manager

def get_db():
    """获取数据库会话的依赖注入函数
    
    Yields:
        Session: 数据库会话
    """
    session = db_manager.get_session()
    try:
        yield session
    finally:
        session.close()