from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.models.gpr_data import GPRData
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/gpr")
def get_gpr_data(
    start_date: Optional[str] = Query(None, description="开始日期，格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期，格式：YYYY-MM-DD"),
    limit: int = Query(100, ge=1, le=1000, description="返回数据条数"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取GPR数据
    
    参数：
    - start_date: 开始日期（可选）
    - end_date: 结束日期（可选）
    - limit: 返回数据条数，默认100，最大1000
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    query = db.query(GPRData)
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(GPRData.month >= start_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            query = query.filter(GPRData.month <= end_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    gpr_data = query.order_by(GPRData.month.desc()).limit(limit).all()
    
    data = [
        {
            "month": gpr.month.strftime("%Y-%m-%d"),
            "gpr": gpr.gpr
        }
        for gpr in gpr_data
    ]
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data,
        "count": len(data)
    }


@router.get("/gpr/latest")
def get_latest_gpr_data(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的GPR数据
    """
    lang = validate_language(lang)
    
    latest = db.query(GPRData).order_by(GPRData.month.desc()).first()
    
    if not latest:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    data = {
        "month": latest.month.strftime("%Y-%m-%d"),
        "gpr": latest.gpr
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/gpr/recent")
def get_recent_gpr_data(
    months: int = Query(12, ge=1, le=240, description="返回最近N个月的数据，默认12个月"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最近N个月的GPR数据
    
    参数：
    - months: 返回最近N个月的数据，默认12个月，最大240个月（20年）
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    start_date = datetime.now() - timedelta(days=months * 30)
    
    gpr_data = db.query(GPRData).filter(
        GPRData.month >= start_date
    ).order_by(GPRData.month.asc()).all()
    
    if not gpr_data:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    data = [
        {
            "month": gpr.month.strftime("%Y-%m-%d"),
            "gpr": gpr.gpr
        }
        for gpr in gpr_data
    ]
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data,
        "count": len(data),
        "period_months": months
    }


@router.get("/gpr/summary")
def get_gpr_summary(
    months: int = Query(12, ge=1, le=240, description="统计月数，默认12个月"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取GPR数据摘要
    
    参数：
    - months: 统计月数，默认12个月，最大240个月（20年）
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    start_date = datetime.now() - timedelta(days=months * 30)
    
    gpr_data = db.query(GPRData).filter(
        GPRData.month >= start_date
    ).order_by(GPRData.month.asc()).all()
    
    if not gpr_data:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    first = gpr_data[0]
    last = gpr_data[-1]
    
    avg_gpr = sum(g.gpr for g in gpr_data if g.gpr) / len([g for g in gpr_data if g.gpr])
    max_gpr = max(g.gpr for g in gpr_data if g.gpr)
    min_gpr = min(g.gpr for g in gpr_data if g.gpr)
    
    gpr_change = None
    if first.gpr and last.gpr:
        gpr_change = last.gpr - first.gpr
        gpr_change_percent = (gpr_change / first.gpr) * 100 if first.gpr != 0 else None
    else:
        gpr_change_percent = None
    
    data = {
        "period_months": months,
        "start_date": first.month.strftime("%Y-%m-%d"),
        "end_date": last.month.strftime("%Y-%m-%d"),
        "latest_gpr": last.gpr,
        "avg_gpr": round(avg_gpr, 4),
        "max_gpr": max_gpr,
        "min_gpr": min_gpr,
        "gpr_change": gpr_change,
        "gpr_change_percent": round(gpr_change_percent, 2) if gpr_change_percent else None
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }
