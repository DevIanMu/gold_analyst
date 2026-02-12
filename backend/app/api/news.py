from fastapi import APIRouter, Query
from typing import Optional, List
from datetime import datetime
from app.database import get_mongo
from bson import ObjectId
from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

Base = declarative_base()


class News(Base):
    __tablename__ = "news"
    
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    content = Column(Text)
    compressed_content = Column(Text)
    source = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False)
    publish_time = Column(DateTime)
    language = Column(String)
    created_at = Column(DateTime, default=datetime.now)


router = APIRouter()


def get_news_db():
    mongo_db = get_mongo()
    if mongo_db is not None:
        return {"type": "mongodb", "collection": mongo_db["news"]}
    else:
        engine = create_engine(f"sqlite:///{settings.SQLITE_DB}")
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        return {"type": "sqlite", "session": SessionLocal()}


@router.get("/list")
def get_news_list(
    source: Optional[str] = Query(None, description="资讯来源，如kitco"),
    language: Optional[str] = Query(None, description="语言，zh或en"),
    limit: int = Query(10, ge=1, le=100, description="返回数量"),
    offset: int = Query(0, ge=0, description="偏移量")
):
    """
    获取资讯列表
    """
    db_info = get_news_db()
    
    try:
        if db_info["type"] == "mongodb":
            news_collection = db_info["collection"]
            query = {}
            if source:
                query["source"] = source
            if language:
                query["language"] = language
            
            news_list = list(news_collection.find(query).sort("publish_time", -1).skip(offset).limit(limit))
            
            result = []
            for news in news_list:
                news["_id"] = str(news["_id"])
                if "publish_time" in news and isinstance(news["publish_time"], datetime):
                    news["publish_time"] = news["publish_time"].isoformat()
                if "created_at" in news and isinstance(news["created_at"], datetime):
                    news["created_at"] = news["created_at"].isoformat()
                result.append(news)
        else:
            session = db_info["session"]
            query = session.query(News)
            if source:
                query = query.filter(News.source == source)
            if language:
                query = query.filter(News.language == language)
            
            news_list = query.order_by(News.publish_time.desc()).offset(offset).limit(limit).all()
            
            result = []
            for news in news_list:
                result.append({
                    "id": news.id,
                    "title": news.title,
                    "content": news.content,
                    "compressed_content": news.compressed_content,
                    "source": news.source,
                    "url": news.url,
                    "publish_time": news.publish_time.isoformat() if news.publish_time else None,
                    "language": news.language,
                    "created_at": news.created_at.isoformat() if news.created_at else None
                })
        
        return {
            "total": len(result),
            "data": result
        }
    finally:
        if db_info["type"] == "sqlite":
            db_info["session"].close()


@router.get("/latest")
def get_latest_news(
    source: Optional[str] = Query(None, description="资讯来源，如kitco"),
    language: Optional[str] = Query(None, description="语言，zh或en"),
    limit: int = Query(5, ge=1, le=20, description="返回数量")
):
    """
    获取最新资讯
    """
    db_info = get_news_db()
    
    try:
        if db_info["type"] == "mongodb":
            news_collection = db_info["collection"]
            query = {}
            if source:
                query["source"] = source
            if language:
                query["language"] = language
            
            news_list = list(news_collection.find(query).sort("publish_time", -1).limit(limit))
            
            result = []
            for news in news_list:
                news["_id"] = str(news["_id"])
                if "publish_time" in news and isinstance(news["publish_time"], datetime):
                    news["publish_time"] = news["publish_time"].isoformat()
                if "created_at" in news and isinstance(news["created_at"], datetime):
                    news["created_at"] = news["created_at"].isoformat()
                result.append(news)
        else:
            session = db_info["session"]
            query = session.query(News)
            if source:
                query = query.filter(News.source == source)
            if language:
                query = query.filter(News.language == language)
            
            news_list = query.order_by(News.publish_time.desc()).limit(limit).all()
            
            result = []
            for news in news_list:
                result.append({
                    "id": news.id,
                    "title": news.title,
                    "content": news.content,
                    "compressed_content": news.compressed_content,
                    "source": news.source,
                    "url": news.url,
                    "publish_time": news.publish_time.isoformat() if news.publish_time else None,
                    "language": news.language,
                    "created_at": news.created_at.isoformat() if news.created_at else None
                })
        
        return {
            "total": len(result),
            "data": result
        }
    finally:
        if db_info["type"] == "sqlite":
            db_info["session"].close()


@router.get("/detail/{news_id}")
def get_news_detail(news_id: str):
    """
    获取资讯详情
    """
    db_info = get_news_db()
    
    try:
        if db_info["type"] == "mongodb":
            news_collection = db_info["collection"]
            try:
                news = news_collection.find_one({"_id": ObjectId(news_id)})
                if not news:
                    return {"error": "资讯不存在"}, 404
                
                news["_id"] = str(news["_id"])
                if "publish_time" in news and isinstance(news["publish_time"], datetime):
                    news["publish_time"] = news["publish_time"].isoformat()
                if "created_at" in news and isinstance(news["created_at"], datetime):
                    news["created_at"] = news["created_at"].isoformat()
                
                return news
            except Exception as e:
                return {"error": str(e)}, 400
        else:
            session = db_info["session"]
            news = session.query(News).filter(News.id == news_id).first()
            
            if not news:
                return {"error": "资讯不存在"}, 404
            
            return {
                "id": news.id,
                "title": news.title,
                "content": news.content,
                "source": news.source,
                "url": news.url,
                "publish_time": news.publish_time.isoformat() if news.publish_time else None,
                "language": news.language,
                "created_at": news.created_at.isoformat() if news.created_at else None
            }
    finally:
        if db_info["type"] == "sqlite":
            db_info["session"].close()
