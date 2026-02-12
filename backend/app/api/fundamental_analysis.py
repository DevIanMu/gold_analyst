from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.ai_reports import AIReport
from app.agents.fundamental_analysis_agent import FundamentalAnalysisAgent
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/fundamental-analysis/latest")
def get_latest_fundamental_analysis(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的基本面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新的基本面分析报告
    """
    lang = validate_language(lang)
    
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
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
                "message": "No fundamental analysis report found",
                "language": lang
            }
    
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/fundamental-analysis/latest/zh")
def get_latest_fundamental_analysis_zh(
    db: Session = Depends(get_db)
):
    """
    获取最新的中文基本面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的中文基本面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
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
                "message": "No Chinese fundamental analysis report found",
                "language": "zh"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "zh"
        }


@router.get("/fundamental-analysis/latest/en")
def get_latest_fundamental_analysis_en(
    db: Session = Depends(get_db)
):
    """
    获取最新的英文基本面分析报告
    
    Args:
        db: 数据库会话
    
    Returns:
        最新的英文基本面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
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
                "message": "No English fundamental analysis report found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/fundamental-analysis/list")
def get_fundamental_analysis_list(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(10, description="返回数量限制"),
    offset: int = Query(0, description="偏移量"),
    db: Session = Depends(get_db)
):
    """
    获取基本面分析报告列表
    
    Args:
        lang: 语言代码，支持zh和en
        limit: 返回数量限制
        offset: 偏移量
        db: 数据库会话
    
    Returns:
        基本面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        reports = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
            AIReport.language == lang
        ).order_by(AIReport.timestamp.desc()).offset(offset).limit(limit).all()
        
        total = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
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


@router.get("/fundamental-analysis/{report_id}")
def get_fundamental_analysis_by_id(
    report_id: int,
    db: Session = Depends(get_db)
):
    """
    根据ID获取基本面分析报告
    
    Args:
        report_id: 报告ID
        db: 数据库会话
    
    Returns:
        基本面分析报告
    """
    try:
        report = db.query(AIReport).filter(
            AIReport.id == report_id,
            AIReport.report_type == "fundamental"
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
                "message": f"Fundamental analysis report with ID {report_id} not found",
                "language": "en"
            }
    
    except Exception as e:
        return {
            "error": "Error",
            "message": str(e),
            "language": "en"
        }


@router.get("/fundamental-analysis/range")
def get_fundamental_analysis_by_date_range(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    start_date: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    根据日期范围获取基本面分析报告
    
    Args:
        lang: 语言代码，支持zh和en
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        db: 数据库会话
    
    Returns:
        基本面分析报告列表
    """
    lang = validate_language(lang)
    
    try:
        query = db.query(AIReport).filter(
            AIReport.report_type == "fundamental",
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


@router.post("/fundamental-analysis/generate")
def generate_fundamental_analysis(
    db: Session = Depends(get_db)
):
    """
    生成并保存基本面分析报告（中英文版本）
    
    Args:
        db: 数据库会话
    
    Returns:
        生成结果
    """
    try:
        agent = FundamentalAnalysisAgent(db)
        result = agent.generate_and_save_report()
        return result
    except Exception as e:
        return {
            "success": False,
            "message": f"生成基本面分析报告失败: {str(e)}",
            "error": str(e)
        }
