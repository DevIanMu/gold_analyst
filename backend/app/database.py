from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# PostgreSQL连接
engine = create_engine(settings.POSTGRES_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Redis连接（延迟初始化）
redis_client = None

def get_redis_client():
    """获取Redis客户端（延迟初始化）"""
    global redis_client
    if redis_client is None:
        try:
            import redis
            redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2
            )
            redis_client.ping()
        except Exception as e:
            print(f"Redis连接失败: {str(e)}")
            redis_client = None
    return redis_client

# MongoDB连接（延迟初始化）
mongo_client = None
mongo_db = None

def get_mongo_client():
    """获取MongoDB客户端（延迟初始化）"""
    global mongo_client, mongo_db
    if mongo_client is None:
        try:
            from pymongo import MongoClient
            mongo_client = MongoClient(settings.MONGODB_URL, serverSelectionTimeoutMS=2000, connectTimeoutMS=2000)
            mongo_client.admin.command('ping')
            mongo_db = mongo_client[settings.MONGODB_DB]
            print(f"MongoDB连接成功: {settings.MONGODB_HOST}:{settings.MONGODB_PORT}")
        except Exception as e:
            print(f"MongoDB连接失败: {str(e)}")
            mongo_client = None
            mongo_db = None
    return mongo_db


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_redis():
    """获取Redis客户端"""
    return get_redis_client()


def get_mongo():
    """获取MongoDB数据库"""
    return get_mongo_client()
