from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.models.gold_price import GoldPrice
from app.models.technical_indicators import TechnicalIndicator
from app.utils.indicators import TechnicalIndicators
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/calculate")
def calculate_indicators(
    period: str = Query("1h", description="周期，支持1h、1d"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    计算技术指标（MACD、RSI、KDJ、MA5、MA10、MA60）
    
    Args:
        period: 周期，支持1h、1d
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        技术指标数据
    """
    # 验证语言代码
    lang = validate_language(lang)
    
    # 验证周期参数
    valid_periods = ["1h", "1d"]
    if period not in valid_periods:
        return {
            "error": get_text("error", lang),
            "message": f"Invalid period. Valid periods are: {', '.join(valid_periods)}",
            "language": lang
        }
    
    # 计算时间范围
    if period == "1h":
        # 1h周期：以最新有效tick时间为基准，往前取30天
        latest_price = db.query(GoldPrice).filter(
            GoldPrice.period == "1h"
        ).order_by(GoldPrice.timestamp.desc()).first()
        
        if latest_price:
            end_time = latest_price.timestamp
        else:
            end_time = datetime.now()
        
        start_time = end_time - timedelta(days=30)
    else:
        # 日线周期：2025.01.01至今
        start_time = datetime(2025, 1, 1)
        end_time = datetime.now()
    
    try:
        # 从数据库查询价格数据
        gold_prices = db.query(GoldPrice).filter(
            GoldPrice.period == period,
            GoldPrice.timestamp >= start_time,
            GoldPrice.timestamp <= end_time
        ).order_by(GoldPrice.timestamp).all()
        
        if not gold_prices:
            return {
                "error": get_text("error", lang),
                "message": "No price data available",
                "language": lang
            }
        
        # 转换为字典列表
        prices_data = []
        for price in gold_prices:
            prices_data.append({
                "timestamp": price.timestamp,
                "open": price.open,
                "high": price.high,
                "low": price.low,
                "close": price.close,
                "volume": price.volume
            })
        
        # 计算技术指标
        indicators_data = TechnicalIndicators.calculate_indicators_from_prices(prices_data)
        
        # 构建结果
        result = {
            "data": {
                "timestamps": [p["timestamp"].isoformat() for p in prices_data],
                "MACD": indicators_data["MACD"],
                "RSI": indicators_data["RSI"],
                "KDJ": indicators_data["KDJ"],
                "MA5": indicators_data["MA5"],
                "MA10": indicators_data["MA10"],
                "MA60": indicators_data["MA60"]
            },
            "period": period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "language": lang
        }
        
        return result
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/latest")
def get_latest_indicators(
    period: str = Query("1h", description="周期，支持1h、1d"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新技术指标（MACD、RSI、KDJ、MA5、MA10、MA60）
    
    Args:
        period: 周期，支持1h、1d
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新技术指标数据
    """
    # 验证语言代码
    lang = validate_language(lang)
    
    # 验证周期参数
    valid_periods = ["1h", "1d"]
    if period not in valid_periods:
        return {
            "error": get_text("error", lang),
            "message": f"Invalid period. Valid periods are: {', '.join(valid_periods)}",
            "language": lang
        }
    
    try:
        # 计算时间范围
        if period == "1h":
            # 1h周期：以最新有效tick时间为基准，往前取30天
            latest_price = db.query(GoldPrice).filter(
                GoldPrice.period == "1h"
            ).order_by(GoldPrice.timestamp.desc()).first()
            
            if latest_price:
                end_time = latest_price.timestamp
            else:
                end_time = datetime.now()
            
            start_time = end_time - timedelta(days=30)
        else:
            # 日线周期：2025.01.01至今
            start_time = datetime(2025, 1, 1)
            end_time = datetime.now()
        
        # 从数据库查询价格数据
        gold_prices = db.query(GoldPrice).filter(
            GoldPrice.period == period,
            GoldPrice.timestamp >= start_time,
            GoldPrice.timestamp <= end_time
        ).order_by(GoldPrice.timestamp).all()
        
        if not gold_prices:
            return {
                "error": get_text("error", lang),
                "message": "No price data available",
                "language": lang
            }
        
        # 转换为字典列表
        prices_data = []
        for price in gold_prices:
            prices_data.append({
                "timestamp": price.timestamp,
                "open": price.open,
                "high": price.high,
                "low": price.low,
                "close": price.close,
                "volume": price.volume
            })
        
        # 计算技术指标
        indicators_data = TechnicalIndicators.calculate_indicators_from_prices(prices_data)
        
        # 获取最新指标值
        latest_macd = indicators_data["MACD"][-1] if indicators_data["MACD"] else None
        latest_rsi = indicators_data["RSI"][-1] if indicators_data["RSI"] else None
        latest_kdj = indicators_data["KDJ"][-1] if indicators_data["KDJ"] else None
        latest_ma5 = indicators_data["MA5"][-1] if indicators_data["MA5"] else None
        latest_ma10 = indicators_data["MA10"][-1] if indicators_data["MA10"] else None
        latest_ma60 = indicators_data["MA60"][-1] if indicators_data["MA60"] else None
        
        # 构建结果
        result = {
            "data": {
                "timestamp": prices_data[-1]["timestamp"].isoformat(),
                "MACD": latest_macd,
                "RSI": latest_rsi,
                "KDJ": latest_kdj,
                "MA5": latest_ma5,
                "MA10": latest_ma10,
                "MA60": latest_ma60
            },
            "period": period,
            "language": lang
        }
        
        return result
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }
