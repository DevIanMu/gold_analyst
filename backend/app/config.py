from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类"""
    # 应用配置
    APP_NAME: str = "黄金分析师"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置
    # PostgreSQL
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "admin"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "example_db"
    
    # SQLite (开发环境)
    SQLITE_DB: str = "test.db"
    
    # MongoDB
    MONGODB_HOST: str = "localhost"
    MONGODB_PORT: int = 27017
    MONGODB_USER: str = "admin"
    MONGODB_PASSWORD: str = "password"
    MONGODB_DB: str = "example_db"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # API密钥
    FRED_API_KEY: str = "your_fred_api_key"
    DOUBAO_API_KEY: str = "your_doubao_api_key"
    QQS_API_KEY: str = "your_qqs_api_key"
    ARK_API_KEY: str = "your_ark_api_key"
    ARK_BASE_URL: str = "https://ark.cn-beijing.volces.com/api/v3"
    ARK_DEFAULT_MODEL: str = "doubao-seed-1-6-lite-251015"
    NEWS_API_KEY: str = "your_news_api_key"
    BLS_API_KEY: str = "your_bls_api_key"
    ALPHAVANTAGE_API_KEY: str = "your_alphavantage_api_key"
    ITICK_API_KEY: str = ""
    INFOWAY_API_KEY: str = ""
    
    # 爬虫配置
    CRAWL_INTERVAL: int = 30  # 爬虫间隔（分钟）
    
    # 数据更新配置
    DATA_UPDATE_INTERVAL: int = 60  # 数据更新间隔（分钟）
    AI_REPORT_INTERVAL: int = 60  # AI报告更新间隔（分钟）
    
    @property
    def POSTGRES_URL(self):
        """数据库连接URL (使用SQLite开发环境)"""
        return f"sqlite:///{self.SQLITE_DB}"
    
    @property
    def MONGODB_URL(self):
        """MongoDB连接URL"""
        return f"mongodb://{self.MONGODB_USER}:{self.MONGODB_PASSWORD}@{self.MONGODB_HOST}:{self.MONGODB_PORT}/{self.MONGODB_DB}"
    
    @property
    def REDIS_URL(self):
        """Redis连接URL"""
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings():
    """获取配置单例"""
    return Settings()


# 导出配置实例
settings = get_settings()
