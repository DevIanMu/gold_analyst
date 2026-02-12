from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.ai_reports import AIReport
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/capital-analysis/latest")
def get_latest_capital_analysis(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的资金面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新的资金面分析报告
    """
    lang = validate_language(lang)
    
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": lang
            }
        else:
            return {
                "error": get_text("error", lang),
                "message": "No capital analysis report found",
                "language": lang
            }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/capital-analysis/latest/zh")
def get_latest_capital_analysis_zh(
    db: Session = Depends(get_db)
):
    """
    获取最新的中文资金面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的中文资金面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == "zh"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": "zh"
            }
        else:
            return {
                "error": "Error",
                "message": "No Chinese capital analysis report found",
                "language": "zh"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "zh"
        }


@router.get("/capital-analysis/latest/en")
def get_latest_capital_analysis_en(
    db: Session = Depends(get_db)
):
    """
    获取最新的英文资金面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的英文资金面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == "en"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": "en"
            }
        else:
            return {
                "error": "Error",
                "message": "No English capital analysis report found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/capital-analysis/list")
def get_capital_analysis_list(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(10, description="返回数量限制"),
    offset: int = Query(0, description="偏移量"),
    db: Session = Depends(get_db)
):
    """
    获取资金面分析报告列表
    
    Args:
        lang: 语言代码，支持zh和en
        limit: 返回数量限制
        offset: 偏移量
        db: 数据库会话
    
    Returns:
        资金面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        reports = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).offset(offset).limit(limit).all()
        
        total = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == lang
        ).count()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "total": total,
            "limit": limit,
            "offset": offset,
            "language": lang
        }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/capital-analysis/{report_id}")
def get_capital_analysis_by_id(
    report_id: int,
    db: Session = Depends(get_db)
):
    """
    根据ID获取资金面分析报告
    
    Args:
        report_id: 报告ID
        db: 数据库会话
    
    Returns:
        资金面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.id == report_id,
            AIReport.report_type == "capital"
        ).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": report.language
            }
        else:
            return {
                "error": "Error",
                "message": f"Capital analysis report with ID {report_id} not found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/capital-analysis/range")
def get_capital_analysis_by_date_range(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    根据日期范围获取资金面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        db: 数据库会话
    
    Returns:
        资金面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        query = db.query(AIReport).filter(
            AIReport.report_type == "capital",
            AIReport.language == lang
        )
        
        if start_date:
            start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(AIReport.timestamp >= start_datetime)
        
        if end_date:
            end_datetime = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(AIReport.timestamp < end_datetime)
        
        reports = query.order_by(AIReport.timestamp.desc()).all()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "start_date": start_date,
            "end_date": end_date,
            "count": len(report_list),
            "language": lang
        }
    
    except ValueError:
        return {
            "error": get_text("error", lang),
            "message": "Invalid date format. Please use YYYY-MM-DD format.",
            "language": lang
        }
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/review/latest")
def get_latest_review(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的24h行情回顾报告
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新的24h行情回顾报告
    """
    lang = validate_language(lang)
    
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": lang
            }
        else:
            return {
                "error": get_text("error", lang),
                "message": "No 24h market review report found",
                "language": lang
            }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/review/latest/zh")
def get_latest_review_zh(
    db: Session = Depends(get_db)
):
    """
    获取最新的中文24h行情回顾报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的中文24h行情回顾报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == "zh"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": "zh"
            }
        else:
            return {
                "error": "Error",
                "message": "No Chinese 24h market review report found",
                "language": "zh"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "zh"
        }


@router.get("/review/latest/en")
def get_latest_review_en(
    db: Session = Depends(get_db)
):
    """
    获取最新的英文24h行情回顾报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的英文24h行情回顾报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == "en"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": "en"
            }
        else:
            return {
                "error": "Error",
                "message": "No English 24h market review report found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/review/list")
def get_review_list(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(10, description="返回数量限制"),
    offset: int = Query(0, description="偏移量"),
    db: Session = Depends(get_db)
):
    """
    获取24h行情回顾报告列表
    
    Args:
        lang: 语言代码，支持zh和en
        limit: 返回数量限制
        offset: 偏移量
        db: 数据库会话
    
    Returns:
        24h行情回顾报告列表
    """
    lang = validate_language(lang)
    
    try:
        reports = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).offset(offset).limit(limit).all()
        
        total = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == lang
        ).count()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "total": total,
            "limit": limit,
            "offset": offset,
            "language": lang
        }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/review/{report_id}")
def get_review_by_id(
    report_id: int,
    db: Session = Depends(get_db)
):
    """
    根据ID获取24h行情回顾报告
    
    Args:
        report_id: 报告ID
        db: 数据库会话
    
    Returns:
        24h行情回顾报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.id == report_id,
            AIReport.report_type == "review"
        ).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": report.language
            }
        else:
            return {
                "error": "Error",
                "message": f"24h market review report with ID {report_id} not found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/review/range")
def get_review_by_date_range(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    根据日期范围获取24h行情回顾报告
    
    Args:
        lang: 语言代码，支持zh和en
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        db: 数据库会话
    
    Returns:
        24h行情回顾报告列表
    """
    lang = validate_language(lang)
    
    try:
        query = db.query(AIReport).filter(
            AIReport.report_type == "review",
            AIReport.language == lang
        )
        
        if start_date:
            start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(AIReport.timestamp >= start_datetime)
        
        if end_date:
            end_datetime = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(AIReport.timestamp < end_datetime)
        
        reports = query.order_by(AIReport.timestamp.desc()).all()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "start_date": start_date,
            "end_date": end_date,
            "count": len(report_list),
            "language": lang
        }
    
    except ValueError:
        return {
            "error": get_text("error", lang),
            "message": "Invalid date format. Please use YYYY-MM-DD format.",
            "language": lang
        }
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/news-analysis/latest")
def get_latest_news_analysis(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的消息面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新的消息面分析报告
    """
    lang = validate_language(lang)
    
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": lang
            }
        else:
            return {
                "error": get_text("error", lang),
                "message": "No news analysis report found",
                "language": lang
            }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/news-analysis/latest/zh")
def get_latest_news_analysis_zh(
    db: Session = Depends(get_db)
):
    """
    获取最新的中文消息面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的中文消息面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == "zh"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": "zh"
            }
        else:
            return {
                "error": "Error",
                "message": "No Chinese news analysis report found",
                "language": "zh"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "zh"
        }


@router.get("/news-analysis/latest/en")
def get_latest_news_analysis_en(
    db: Session = Depends(get_db)
):
    """
    获取最新的英文消息面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的英文消息面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == "en"
        ).order_by(AIReport.timestamp.desc()).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "language": report.created_at.isoformat() if report.created_at else None
                },
                "language": "en"
            }
        else:
            return {
                "error": "Error",
                "message": "No English news analysis report found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/news-analysis/list")
def get_news_analysis_list(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(10, description="返回数量限制"),
    offset: int = Query(0, description="偏移量"),
    db: Session = Depends(get_db)
):
    """
    获取消息面分析报告列表
    
    Args:
        lang: 语言代码，支持zh和en
        limit: 返回数量限制
        offset: 偏移量
        db: 数据库会话
    
    Returns:
        消息面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        reports = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).offset(offset).limit(limit).all()
        
        total = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == lang
        ).count()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "total": total,
            "limit": limit,
            "offset": offset,
            "language": lang
        }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/news-analysis/{report_id}")
def get_news_analysis_by_id(
    report_id: int,
    db: Session = Depends(get_db)
):
    """
    根据ID获取消息面分析报告
    
    Args:
        report_id: 报告ID
        db: 数据库会话
    
    Returns:
        消息面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.id == report_id,
            AIReport.report_type == "news"
        ).first()
        
        if report:
            return {
                "data": {
                    "id": report.id,
                    "report_type": report.report_type,
                    "language": report.language,
                    "content": report.content,
                    "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                    "created_at": report.created_at.isoformat() if report.created_at else None
                },
                "language": report.language
            }
        else:
            return {
                "error": "Error",
                "message": f"News analysis report with ID {report_id} not found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/news-analysis/range")
def get_news_analysis_by_date_range(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    根据日期范围获取消息面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        db: 数据库会话
    
    Returns:
        消息面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        query = db.query(AIReport).filter(
            AIReport.report_type == "news",
            AIReport.language == lang
        )
        
        if start_date:
            start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(AIReport.timestamp >= start_datetime)
        
        if end_date:
            end_datetime = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(AIReport.timestamp < end_datetime)
        
        reports = query.order_by(AIReport.timestamp.desc()).all()
        
        report_list = []
        for report in reports:
            report_list.append({
                "id": report.id,
                "report_type": report.report_type,
                "language": report.language,
                "content": report.content,
                "timestamp": report.timestamp.isoformat() if report.timestamp else None,
                "created_at": report.created_at.isoformat() if report.created_at else None
            })
        
        return {
            "data": report_list,
            "start_date": start_date,
            "end_date": end_date,
            "count": len(report_list),
            "language": lang
        }
    
    except ValueError:
        return {
            "error": get_text("error", lang),
            "message": "Invalid date format. Please use YYYY-MM-DD format.",
            "language": lang
        }
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }
