from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
from app.database import get_db
from app.models.macro_data import MacroData
from app.utils.i18n import get_text, validate_language

router = APIRouter()


def format_macro_data(data: MacroData) -> dict:
    """格式化宏观数据"""
    return {
        "timestamp": data.timestamp.isoformat(),
        "value": data.value,
        "change": data.change,
        "change_percent": data.change_percent
    }


@router.get("/dxy")
def get_dxy_data(
    period: str = Query("1h", description="周期：1h或1d"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(72, description="返回数据条数")
):
    """
    获取美元指数数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        data_type = f"dxy_{period}"
        
        query = db.query(MacroData).filter(
            MacroData.data_type == data_type
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        
        # 按时间升序排列
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/fed-funds-rate")
def get_fed_funds_rate(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(365, description="返回数据条数")
):
    """
    获取美联储利率数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).filter(
            MacroData.data_type == "fed_funds_rate"
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/cpi")
def get_cpi_data(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(365, description="返回数据条数")
):
    """
    获取CPI数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).filter(
            MacroData.data_type == "cpi"
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/nonfarm-payrolls")
def get_nonfarm_payrolls(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(365, description="返回数据条数")
):
    """
    获取非农就业数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).filter(
            MacroData.data_type == "nonfarm_payrolls"
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/nonfarm-payrolls/latest")
def get_latest_nonfarm_payrolls(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新的非农就业数据（优先返回有变化值的数据）
    """
    lang = validate_language(lang)
    
    try:
        latest = db.query(MacroData).filter(
            MacroData.data_type == "nonfarm_payrolls",
            MacroData.change != None,
            MacroData.change != 0
        ).order_by(MacroData.timestamp.desc()).first()
        
        if not latest:
            latest = db.query(MacroData).filter(
                MacroData.data_type == "nonfarm_payrolls"
            ).order_by(MacroData.timestamp.desc()).first()
        
        if not latest:
            return {
                "success": False,
                "message": get_text("no_data_available", lang),
                "data": None
            }
        
        return {
            "success": True,
            "message": get_text("data_retrieved_successfully", lang),
            "data": {
                "timestamp": latest.timestamp.isoformat(),
                "value": latest.value,
                "change": latest.change,
                "change_percent": latest.change_percent
            }
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }


@router.get("/dgs10")
def get_dgs10_data(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(30, description="返回数据条数")
):
    """
    获取10年期名义国债收益率数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).filter(
            MacroData.data_type == "dgs10"
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/dfii10")
def get_dfii10_data(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(30, description="返回数据条数")
):
    """
    获取10年期TIPS收益率数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).filter(
            MacroData.data_type == "dfii10"
        ).order_by(MacroData.timestamp.desc()).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": [format_macro_data(item) for item in data_list]
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/overview")
def get_macro_overview(
    lang: str = Query("zh", description="语言代码，支持zh和en")
):
    """
    获取宏观经济数据概览（最新数据）
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        # 获取各类数据的最新值
        data_types = ["dxy_1h", "dxy_1d", "fed_funds_rate", "cpi", "nonfarm_payrolls", "dgs10", "dfii10"]
        overview = {}
        
        for data_type in data_types:
            latest = db.query(MacroData).filter(
                MacroData.data_type == data_type
            ).order_by(MacroData.timestamp.desc()).first()
            
            if latest:
                overview[data_type] = {
                    "timestamp": latest.timestamp.isoformat(),
                    "value": latest.value,
                    "change": latest.change,
                    "change_percent": latest.change_percent
                }
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": overview
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/all")
def get_all_macro_data(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    limit: int = Query(30, description="返回数据条数")
):
    """
    获取所有宏观数据
    """
    lang = validate_language(lang)
    db = next(get_db())
    
    try:
        query = db.query(MacroData).order_by(
            MacroData.timestamp.desc()
        ).limit(limit)
        
        data_list = query.all()
        data_list.reverse()
        
        # 按数据类型分组
        grouped_data = {}
        for item in data_list:
            if item.data_type not in grouped_data:
                grouped_data[item.data_type] = []
            grouped_data[item.data_type].append(format_macro_data(item))
        
        return {
            "success": True,
            "message": get_text("data_fetch_success", lang),
            "data": grouped_data
        }
    except Exception as e:
        return {
            "success": False,
            "message": get_text("data_fetch_error", lang),
            "error": str(e)
        }
    finally:
        db.close()
