from fastapi import APIRouter, Depends, Query
from redis import Redis
from pymongo.database import Database
from sqlalchemy.orm import Session
from app.database import get_db, get_redis, get_mongo
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/check")
def health_check(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
    mongo_db: Database = Depends(get_mongo)
):
    """健康检查接口"""
    # 验证语言代码
    lang = validate_language(lang)
    
    # 检查数据库连接
    try:
        db.execute("SELECT 1")
        db_status = get_text("healthy", lang)
    except Exception as e:
        db_status = f"{get_text('unhealthy', lang)}: {str(e)}"
    
    # 检查Redis连接
    try:
        redis_client.ping()
        redis_status = get_text("healthy", lang)
    except Exception as e:
        redis_status = f"{get_text('unhealthy', lang)}: {str(e)}"
    
    # 检查MongoDB连接
    try:
        mongo_db.command("ping")
        mongo_status = get_text("healthy", lang)
    except Exception as e:
        mongo_status = f"{get_text('unhealthy', lang)}: {str(e)}"
    
    overall_status = get_text("healthy", lang) if all(s == get_text("healthy", lang) for s in [db_status, redis_status, mongo_status]) else get_text("unhealthy", lang)
    
    return {
        "status": overall_status,
        "components": {
            "database": db_status,
            "redis": redis_status,
            "mongodb": mongo_status
        },
        "language": lang
    }


@router.get("/version")
def version_check(
    lang: str = Query("zh", description="语言代码，支持zh和en")
):
    """版本检查接口"""
    # 验证语言代码
    lang = validate_language(lang)
    
    return {
        "version": "1.0.0",
        "api_version": "v1",
        "language": lang
    }


@router.get("/languages")
def get_languages():
    """获取支持的语言列表"""
    from app.utils.i18n import get_languages as i18n_get_languages
    return {
        "languages": i18n_get_languages()
    }
