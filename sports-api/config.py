# 体育教学辅助网站 - 配置文件

import os
import secrets
from typing import Optional, List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用基础配置
    app_name: str = "体育教学辅助网站API"
    app_version: str = "1.0.0"
    debug: bool = False  # 生产环境默认关闭调试
    environment: str = "production"
    
    # 数据库配置
    database_url: str = "postgresql://sports_user:sports_password@postgres:5432/sports_db"
    database_host: Optional[str] = "postgres"
    database_port: Optional[int] = 5432
    database_name: Optional[str] = "sports_db"
    database_user: Optional[str] = "sports_user"
    database_password: Optional[str] = None
    
    # JWT配置 - 生产环境使用强密钥
    secret_key: str = secrets.token_urlsafe(32)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8  # 8小时，更安全的过期时间
    refresh_token_expire_days: int = 7  # 刷新令牌7天过期
    
    # Redis配置（用于缓存和会话）
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    redis_db: int = 0
    redis_url: Optional[str] = None
    
    # 文件上传配置
    upload_dir: str = "uploads"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_extensions: List[str] = [".jpg", ".jpeg", ".png", ".pdf", ".xlsx", ".xls"]
    
    # CORS配置 - 生产环境严格控制
    cors_origins: List[str] = [
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    cors_allow_headers: List[str] = ["*"]
    
    # 安全配置
    allowed_hosts: List[str] = ["yourdomain.com", "www.yourdomain.com", "localhost"]
    secure_cookies: bool = True
    session_cookie_secure: bool = True
    session_cookie_httponly: bool = True
    session_cookie_samesite: str = "lax"
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    log_max_size: int = 10 * 1024 * 1024  # 10MB
    log_backup_count: int = 5
    
    # 限流配置
    rate_limit_per_minute: int = 60
    rate_limit_burst: int = 100
    
    # 监控配置
    enable_metrics: bool = True
    metrics_port: int = 9090
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # 允许额外字段

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 开发环境配置（但允许环境变量覆盖）
        if not os.getenv("ENVIRONMENT"):
            self.environment = "development"
        if not os.getenv("DEBUG"):
            self.debug = True  # 只有在没有环境变量时才设置默认值
        if not os.getenv("DATABASE_URL"):
            # 使用绝对路径，确保数据库在sports-api目录下
            import pathlib
            db_path = pathlib.Path(__file__).parent / "sports_teaching.db"
            # 转换为绝对路径并使用正斜杠（SQLite需要）
            db_path_str = str(db_path.absolute()).replace("\\", "/")
            self.database_url = f"sqlite:///{db_path_str}"
        if not os.getenv("CORS_ORIGINS"):
            self.cors_origins = [
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:5173",
                "http://localhost:5174",
                "http://127.0.0.1:5173",
                "http://127.0.0.1:5174"
            ]
        self.secure_cookies = False
        self.session_cookie_secure = False
        self.allowed_hosts = ["localhost", "127.0.0.1"]

# 创建全局配置实例
settings = Settings()

# 环境变量覆盖配置
if os.getenv("DATABASE_URL"):
    settings.database_url = os.getenv("DATABASE_URL")

if os.getenv("REDIS_URL"):
    settings.redis_url = os.getenv("REDIS_URL")

if os.getenv("SECRET_KEY"):
    settings.secret_key = os.getenv("SECRET_KEY")

if os.getenv("DEBUG"):
    settings.debug = os.getenv("DEBUG").lower() == "true"

if os.getenv("ENVIRONMENT"):
    settings.environment = os.getenv("ENVIRONMENT")

if os.getenv("CORS_ORIGINS"):
    import json
    try:
        settings.cors_origins = json.loads(os.getenv("CORS_ORIGINS"))
    except:
        settings.cors_origins = os.getenv("CORS_ORIGINS").split(",")

if os.getenv("ALLOWED_HOSTS"):
    import json
    try:
        settings.allowed_hosts = json.loads(os.getenv("ALLOWED_HOSTS"))
    except:
        settings.allowed_hosts = os.getenv("ALLOWED_HOSTS").split(",")

# 生产环境安全检查
if settings.environment == "production":
    if settings.secret_key == "your-secret-key-change-in-production":
        raise ValueError("生产环境必须设置安全的SECRET_KEY")
    if settings.debug:
        settings.debug = False
        print("警告：生产环境已强制关闭调试模式")
    settings.log_level = "WARNING"