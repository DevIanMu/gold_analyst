from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.models.gld_holdings import GLDHolding
from app.models.iau_holdings import IAUHolding
from app.models.cot_report import COTReport
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/gld")
def get_gld_holdings(
    start_date: Optional[str] = Query(None, description="开始日期，格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期，格式：YYYY-MM-DD"),
    limit: int = Query(100, ge=1, le=1000, description="返回数据条数"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取GLD持仓数据
    
    参数：
    - start_date: 开始日期（可选）
    - end_date: 结束日期（可选）
    - limit: 返回数据条数，默认100，最大1000
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    query = db.query(GLDHolding)
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(GLDHolding.date >= start_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            query = query.filter(GLDHolding.date <= end_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    holdings = query.order_by(GLDHolding.date.desc()).limit(limit).all()
    
    data = [
        {
            "date": holding.date.strftime("%Y-%m-%d"),
            "gld_close": holding.gld_close,
            "nav_per_gld_in_gold": holding.nav_per_gld_in_gold,
            "nav_share_1030am": holding.nav_share_1030am,
            "indicative_price_415pm": holding.indicative_price_415pm,
            "bid_ask_midpoint_415pm": holding.bid_ask_midpoint_415pm,
            "premium_discount": holding.premium_discount,
            "daily_share_volume": holding.daily_share_volume,
            "total_nav_ounces": holding.total_nav_ounces,
            "total_nav_tonnes": holding.total_nav_tonnes,
            "total_nav_value": holding.total_nav_value
        }
        for holding in holdings
    ]
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data,
        "count": len(data)
    }


@router.get("/gld/latest")
def get_latest_gld_holding(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的GLD持仓数据
    """
    lang = validate_language(lang)
    
    latest = db.query(GLDHolding).order_by(GLDHolding.date.desc()).first()
    
    if not latest:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    data = {
        "date": latest.date.strftime("%Y-%m-%d"),
        "gld_close": latest.gld_close,
        "nav_per_gld_in_gold": latest.nav_per_gld_in_gold,
        "nav_share_1030am": latest.nav_share_1030am,
        "indicative_price_415pm": latest.indicative_price_415pm,
        "bid_ask_midpoint_415pm": latest.bid_ask_midpoint_415pm,
        "premium_discount": latest.premium_discount,
        "daily_share_volume": latest.daily_share_volume,
        "total_nav_ounces": latest.total_nav_ounces,
        "total_nav_tonnes": latest.total_nav_tonnes,
        "total_nav_value": latest.total_nav_value
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/cot")
def get_cot_reports(
    start_date: Optional[str] = Query(None, description="开始日期，格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期，格式：YYYY-MM-DD"),
    limit: int = Query(100, ge=1, le=1000, description="返回数据条数"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取COT报告数据
    
    参数：
    - start_date: 开始日期（可选）
    - end_date: 结束日期（可选）
    - limit: 返回数据条数，默认100，最大1000
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    query = db.query(COTReport)
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(COTReport.report_date >= start_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            query = query.filter(COTReport.report_date <= end_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    reports = query.order_by(COTReport.report_date.desc()).limit(limit).all()
    
    data = [
        {
            "report_date": report.report_date.strftime("%Y-%m-%d"),
            "producer_merchant_open_interest": report.producer_merchant_open_interest,
            "producer_merchant_long": report.producer_merchant_long,
            "producer_merchant_short": report.producer_merchant_short,
            "swap_dealers_open_interest": report.swap_dealers_open_interest,
            "swap_dealers_long": report.swap_dealers_long,
            "swap_dealers_short": report.swap_dealers_short,
            "managed_money_open_interest": report.managed_money_open_interest,
            "managed_money_long": report.managed_money_long,
            "managed_money_short": report.managed_money_short,
            "other_reportables_open_interest": report.other_reportables_open_interest,
            "other_reportables_long": report.other_reportables_long,
            "other_reportables_short": report.other_reportables_short,
            "nonreportable_open_interest": report.nonreportable_open_interest,
            "nonreportable_long": report.nonreportable_long,
            "nonreportable_short": report.nonreportable_short,
            "commercial_long": report.commercial_long,
            "commercial_short": report.commercial_short,
            "commercial_net": report.commercial_net,
            "all_long": report.all_long,
            "all_short": report.all_short,
            "all_open_interest": report.all_open_interest
        }
        for report in reports
    ]
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data,
        "count": len(data)
    }


@router.get("/cot/latest")
def get_latest_cot_report(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的COT报告数据
    """
    lang = validate_language(lang)
    
    latest = db.query(COTReport).order_by(COTReport.report_date.desc()).first()
    
    if not latest:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    data = {
        "report_date": latest.report_date.strftime("%Y-%m-%d"),
        "producer_merchant_open_interest": latest.producer_merchant_open_interest,
        "producer_merchant_long": latest.producer_merchant_long,
        "producer_merchant_short": latest.producer_merchant_short,
        "swap_dealers_open_interest": latest.swap_dealers_open_interest,
        "swap_dealers_long": latest.swap_dealers_long,
        "swap_dealers_short": latest.swap_dealers_short,
        "managed_money_open_interest": latest.managed_money_open_interest,
        "managed_money_long": latest.managed_money_long,
        "managed_money_short": latest.managed_money_short,
        "other_reportables_open_interest": latest.other_reportables_open_interest,
        "other_reportables_long": latest.other_reportables_long,
        "other_reportables_short": latest.other_reportables_short,
        "nonreportable_open_interest": latest.nonreportable_open_interest,
        "nonreportable_long": latest.nonreportable_long,
        "nonreportable_short": latest.nonreportable_short,
        "commercial_long": latest.commercial_long,
        "commercial_short": latest.commercial_short,
        "commercial_net": latest.commercial_net,
        "all_long": latest.all_long,
        "all_short": latest.all_short,
        "all_open_interest": latest.all_open_interest
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/cot/summary")
def get_cot_summary(
    weeks: int = Query(4, ge=1, le=52, description="统计周数，默认4周"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取COT报告数据摘要
    
    参数：
    - weeks: 统计周数，默认4周，最大52周
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    start_date = datetime.now() - timedelta(weeks=weeks)
    
    reports = db.query(COTReport).filter(
        COTReport.report_date >= start_date
    ).order_by(COTReport.report_date.asc()).all()
    
    if not reports:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    first = reports[0]
    last = reports[-1]
    
    avg_commercial_long = sum(r.commercial_long for r in reports if r.commercial_long) / len([r for r in reports if r.commercial_long])
    avg_commercial_short = sum(r.commercial_short for r in reports if r.commercial_short) / len([r for r in reports if r.commercial_short])
    avg_managed_money_long = sum(r.managed_money_long for r in reports if r.managed_money_long) / len([r for r in reports if r.managed_money_long])
    avg_managed_money_short = sum(r.managed_money_short for r in reports if r.managed_money_short) / len([r for r in reports if r.managed_money_short])
    
    commercial_net_change = None
    if first.commercial_net is not None and last.commercial_net is not None:
        commercial_net_change = last.commercial_net - first.commercial_net
    
    data = {
        "period_weeks": weeks,
        "start_date": first.report_date.strftime("%Y-%m-%d"),
        "end_date": last.report_date.strftime("%Y-%m-%d"),
        "latest_commercial_long": last.commercial_long,
        "latest_commercial_short": last.commercial_short,
        "latest_commercial_net": last.commercial_net,
        "avg_commercial_long": round(avg_commercial_long, 2),
        "avg_commercial_short": round(avg_commercial_short, 2),
        "commercial_net_change": commercial_net_change,
        "latest_managed_money_long": last.managed_money_long,
        "latest_managed_money_short": last.managed_money_short,
        "avg_managed_money_long": round(avg_managed_money_long, 2),
        "avg_managed_money_short": round(avg_managed_money_short, 2),
        "latest_all_open_interest": last.all_open_interest
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/iau")
def get_iau_holdings(
    start_date: Optional[str] = Query(None, description="开始日期，格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期，格式：YYYY-MM-DD"),
    limit: int = Query(100, ge=1, le=1000, description="返回数据条数"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取IAU持仓数据
    
    参数：
    - start_date: 开始日期（可选）
    - end_date: 结束日期（可选）
    - limit: 返回数据条数，默认100，最大1000
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    query = db.query(IAUHolding)
    
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(IAUHolding.date >= start_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            query = query.filter(IAUHolding.date <= end_dt)
        except ValueError:
            return {
                "success": False,
                "message": get_text("invalid_date_format", lang),
                "data": None
            }
    
    holdings = query.order_by(IAUHolding.date.desc()).limit(limit).all()
    
    data = [
        {
            "date": holding.date.strftime("%Y-%m-%d"),
            "nav_per_share": holding.nav_per_share,
            "ex_dividends": holding.ex_dividends,
            "shares_outstanding": holding.shares_outstanding,
            "total_nav": holding.total_nav
        }
        for holding in holdings
    ]
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data,
        "count": len(data)
    }


@router.get("/iau/latest")
def get_latest_iau_holding(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的IAU持仓数据
    """
    lang = validate_language(lang)
    
    latest = db.query(IAUHolding).order_by(IAUHolding.date.desc()).first()
    
    if not latest:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    data = {
        "date": latest.date.strftime("%Y-%m-%d"),
        "nav_per_share": latest.nav_per_share,
        "ex_dividends": latest.ex_dividends,
        "shares_outstanding": latest.shares_outstanding,
        "total_nav": latest.total_nav
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/iau/summary")
def get_iau_summary(
    days: int = Query(30, ge=1, le=365, description="统计天数，默认30天"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取IAU持仓数据摘要
    
    参数：
    - days: 统计天数，默认30天，最大365天
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    start_date = datetime.now() - timedelta(days=days)
    
    holdings = db.query(IAUHolding).filter(
        IAUHolding.date >= start_date
    ).order_by(IAUHolding.date.asc()).all()
    
    if not holdings:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    first = holdings[0]
    last = holdings[-1]
    
    avg_nav_per_share = sum(h.nav_per_share for h in holdings if h.nav_per_share) / len([h for h in holdings if h.nav_per_share])
    avg_shares_outstanding = sum(h.shares_outstanding for h in holdings if h.shares_outstanding) / len([h for h in holdings if h.shares_outstanding])
    
    nav_change = None
    if first.nav_per_share and last.nav_per_share:
        nav_change = last.nav_per_share - first.nav_per_share
        nav_change_percent = (nav_change / first.nav_per_share) * 100 if first.nav_per_share != 0 else None
    else:
        nav_change_percent = None
    
    data = {
        "period_days": days,
        "start_date": first.date.strftime("%Y-%m-%d"),
        "end_date": last.date.strftime("%Y-%m-%d"),
        "latest_nav_per_share": last.nav_per_share,
        "avg_nav_per_share": round(avg_nav_per_share, 2),
        "nav_change": nav_change,
        "nav_change_percent": round(nav_change_percent, 2) if nav_change_percent else None,
        "avg_shares_outstanding": round(avg_shares_outstanding, 2),
        "latest_shares_outstanding": last.shares_outstanding,
        "latest_total_nav": last.total_nav
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }


@router.get("/gld/summary")
def get_gld_summary(
    days: int = Query(30, ge=1, le=365, description="统计天数，默认30天"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取GLD持仓数据摘要
    
    参数：
    - days: 统计天数，默认30天，最大365天
    - lang: 语言代码，支持zh和en
    """
    lang = validate_language(lang)
    
    start_date = datetime.now() - timedelta(days=days)
    
    holdings = db.query(GLDHolding).filter(
        GLDHolding.date >= start_date
    ).order_by(GLDHolding.date.asc()).all()
    
    if not holdings:
        return {
            "success": False,
            "message": get_text("no_data_available", lang),
            "data": None
        }
    
    first = holdings[0]
    last = holdings[-1]
    
    avg_nav_tonnes = sum(h.total_nav_tonnes for h in holdings if h.total_nav_tonnes) / len([h for h in holdings if h.total_nav_tonnes])
    avg_daily_volume = sum(h.daily_share_volume for h in holdings if h.daily_share_volume) / len([h for h in holdings if h.daily_share_volume])
    
    nav_change = None
    if first.total_nav_tonnes and last.total_nav_tonnes:
        nav_change = last.total_nav_tonnes - first.total_nav_tonnes
        nav_change_percent = (nav_change / first.total_nav_tonnes) * 100 if first.total_nav_tonnes != 0 else None
    else:
        nav_change_percent = None
    
    data = {
        "period_days": days,
        "start_date": first.date.strftime("%Y-%m-%d"),
        "end_date": last.date.strftime("%Y-%m-%d"),
        "latest_nav_tonnes": last.total_nav_tonnes,
        "avg_nav_tonnes": round(avg_nav_tonnes, 2),
        "nav_change": nav_change,
        "nav_change_percent": round(nav_change_percent, 2) if nav_change_percent else None,
        "avg_daily_volume": round(avg_daily_volume, 2),
        "latest_gld_close": last.gld_close,
        "latest_premium_discount": last.premium_discount
    }
    
    return {
        "success": True,
        "message": get_text("data_retrieved_successfully", lang),
        "data": data
    }
