# 优化的数据库配置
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
