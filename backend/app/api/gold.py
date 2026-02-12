from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
import requests
import json
import os
from app.database import get_db
from app.models.gold_price import GoldPrice
from app.utils.i18n import get_text, validate_language

router = APIRouter()


@router.get("/price")
def get_gold_price(
    period: str = Query("1h", description="周期，支持1h、1d"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取黄金价格行情
    
    Args:
        period: 周期，支持1h、1d
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        黄金价格行情数据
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
    try:
        if period == "1h":
            # 1h周期：直接获取最近24条有效数据，不按时间范围限制
            gold_prices = db.query(GoldPrice).filter(
                GoldPrice.period == "1h"
            ).order_by(GoldPrice.timestamp.desc()).limit(24).all()
            
            # 反转数据，按时间升序排列
            gold_prices = list(reversed(gold_prices))
            
            # 计算实际时间范围
            if gold_prices:
                start_time = gold_prices[0].timestamp
                end_time = gold_prices[-1].timestamp
            else:
                start_time = datetime.now() - timedelta(hours=24)
                end_time = datetime.now()
        else:
            # 日线周期：2025.01.01至今
            start_time = datetime(2025, 1, 1)
            end_time = datetime.now()
            
            gold_prices = db.query(GoldPrice).filter(
                GoldPrice.period == period,
                GoldPrice.timestamp >= start_time,
                GoldPrice.timestamp <= end_time
            ).order_by(GoldPrice.timestamp).all()
        
        # 转换为字典列表
        price_data = []
        for price in gold_prices:
            price_data.append({
                "id": price.id,
                "timestamp": price.timestamp.isoformat(),
                "period": price.period,
                "open": price.open,
                "high": price.high,
                "low": price.low,
                "close": price.close,
                "volume": price.volume
            })
        
        # 如果数据库中没有数据，从QQS API获取
        if not price_data:
            # QQS API配置
            base_url = "https://api.qos.hk"
            api_key = os.getenv("QQS_API_KEY")
            
            if not api_key:
                return {
                    "error": get_text("error", lang),
                    "message": "QQS_API_KEY not found",
                    "language": lang
                }
            
            # K线类型映射
            kline_types = {
                "1h": 60,    # hour1
                "1d": 1001   # day
            }
            
            # 计算请求的K线数量
            if period == "1h":
                count = 24
            else:
                count = 365
            
            # 构建请求
            url = f"{base_url}/kline?key={api_key}"
            payload = {
                "kline_reqs": [
                    {
                        "c": "CM:XAUUSD",  # 黄金的代码
                        "co": count,       # 请求K线数量
                        "a": 0,            # 不复权
                        "kt": kline_types[period]
                    }
                ]
            }
            
            # 调用QQS API
            response = requests.post(
                url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(payload)
            )
            response.raise_for_status()
            data = response.json()
            
            # 处理响应数据
            if "data" in data and len(data["data"]) > 0:
                gold_data = data["data"][0]
                k_data = gold_data.get('k', [])
                if k_data is None:
                    k_data = []
                
                for item in k_data:
                    timestamp = datetime.fromtimestamp(item.get('t', 0) / 1000)
                    
                    # 只保存符合时间范围的数据
                    if timestamp < start_time or timestamp > end_time:
                        continue
                    
                    price_data.append({
                        "timestamp": timestamp.isoformat(),
                        "period": period,
                        "open": float(item.get('o', 0)),
                        "high": float(item.get('h', 0)),
                        "low": float(item.get('l', 0)),
                        "close": float(item.get('c', 0)),
                        "volume": float(item.get('v', 0)) if item.get('v') is not None else None
                    })
        
        return {
            "data": price_data,
            "period": period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "language": lang
        }
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/latest")
def get_latest_gold_price(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取最新黄金价格
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        最新黄金价格数据
    """
    # 验证语言代码
    lang = validate_language(lang)
    
    try:
        # 从数据库查询最新价格
        latest_price = db.query(GoldPrice).filter(
            GoldPrice.period == "1h"
        ).order_by(GoldPrice.timestamp.desc()).first()
        
        if latest_price:
            return {
                "data": {
                    "id": latest_price.id,
                    "timestamp": latest_price.timestamp.isoformat(),
                    "period": latest_price.period,
                    "open": latest_price.open,
                    "high": latest_price.high,
                    "low": latest_price.low,
                    "close": latest_price.close,
                    "volume": latest_price.volume
                },
                "language": lang
            }
        else:
            # 如果数据库中没有数据，从QQS API获取
            base_url = "https://api.qos.hk"
            api_key = os.getenv("QQS_API_KEY")
            
            if not api_key:
                return {
                    "error": get_text("error", lang),
                    "message": "QQS_API_KEY not found",
                    "language": lang
                }
            
            url = f"{base_url}/kline?key={api_key}"
            payload = {
                "kline_reqs": [
                    {
                        "c": "CM:XAUUSD",
                        "co": 1,      # 只请求1根K线
                        "a": 0,
                        "kt": 60     # 1h周期
                    }
                ]
            }
            
            response = requests.post(
                url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(payload)
            )
            response.raise_for_status()
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                gold_data = data["data"][0]
                k_data = gold_data.get('k', [])
                if k_data is None:
                    k_data = []
                
                if k_data:
                    item = k_data[0]
                    timestamp = datetime.fromtimestamp(item.get('ts', 0))
                    return {
                        "data": {
                            "timestamp": timestamp.isoformat(),
                            "period": "1h",
                            "open": float(item.get('o', 0)),
                            "high": float(item.get('h', 0)),
                            "low": float(item.get('l', 0)),
                            "close": float(item.get('cl', 0)),
                            "volume": float(item.get('v', 0)) if item.get('v') is not None else None
                        },
                        "language": lang
                    }
            
            return {
                "error": get_text("error", lang),
                "message": "No data available",
                "language": lang
            }
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/chart")
def get_gold_chart_data(
    period: str = Query("1h", description="周期，支持1h、1d"),
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取黄金价格图表数据
    
    Args:
        period: 周期，支持1h、1d
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        黄金价格图表数据（时间戳和收盘价）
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
    try:
        if period == "1h":
            # 1h周期：直接获取最近24条有效数据，不按时间范围限制
            gold_prices = db.query(GoldPrice).filter(
                GoldPrice.period == "1h"
            ).order_by(GoldPrice.timestamp.desc()).limit(24).all()
            
            # 反转数据，按时间升序排列
            gold_prices = list(reversed(gold_prices))
            
            # 计算实际时间范围
            if gold_prices:
                start_time = gold_prices[0].timestamp
                end_time = gold_prices[-1].timestamp
            else:
                start_time = datetime.now() - timedelta(hours=24)
                end_time = datetime.now()
        else:
            # 日线周期：2025.01.01至今
            start_time = datetime(2025, 1, 1)
            end_time = datetime.now()
            
            gold_prices = db.query(GoldPrice).filter(
                GoldPrice.period == period,
                GoldPrice.timestamp >= start_time,
                GoldPrice.timestamp <= end_time
            ).order_by(GoldPrice.timestamp).all()
        
        # 转换为图表数据（时间戳和收盘价）
        chart_data = []
        for price in gold_prices:
            chart_data.append({
                "timestamp": price.timestamp.isoformat(),
                "price": price.close
            })
        
        # 如果数据库中没有数据，从QQS API获取
        if not chart_data:
            # QQS API配置
            base_url = "https://api.qos.hk"
            api_key = os.getenv("QQS_API_KEY")
            
            if not api_key:
                return {
                    "error": get_text("error", lang),
                    "message": "QQS_API_KEY not found",
                    "language": lang
                }
            
            # K线类型映射
            kline_types = {
                "1h": 60,    # hour1
                "1d": 1001   # day
            }
            
            # 计算请求的K线数量
            if period == "1h":
                count = 24
            else:
                count = 365
            
            # 构建请求
            url = f"{base_url}/kline?key={api_key}"
            payload = {
                "kline_reqs": [
                    {
                        "c": "CM:XAUUSD",  # 黄金的代码
                        "co": count,       # 请求K线数量
                        "a": 0,            # 不复权
                        "kt": kline_types[period]
                    }
                ]
            }
            
            # 调用QQS API
            response = requests.post(
                url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(payload)
            )
            response.raise_for_status()
            data = response.json()
            
            # 处理响应数据
            if "data" in data and len(data["data"]) > 0:
                gold_data = data["data"][0]
                k_data = gold_data.get('k', [])
                if k_data is None:
                    k_data = []
                
                for item in k_data:
                    timestamp = datetime.fromtimestamp(item.get('t', 0) / 1000)
                    
                    # 只保存符合时间范围的数据
                    if timestamp < start_time or timestamp > end_time:
                        continue
                    
                    chart_data.append({
                        "timestamp": timestamp.isoformat(),
                        "price": float(item.get('c', 0))
                    })
        
        return {
            "data": chart_data,
            "period": period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "language": lang
        }
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }


@router.get("/overview")
def get_gold_overview(
    lang: str = Query("zh", description="语言代码，支持zh和en"),
    db: Session = Depends(get_db)
):
    """
    获取24小时黄金价格行情概览
    
    Args:
        lang: 语言代码，支持zh和en
        db: 数据库会话
    
    Returns:
        24小时黄金价格行情概览数据
    """
    # 验证语言代码
    lang = validate_language(lang)
    
    try:
        # 计算时间范围：以最新有效tick时间为基准，往前取24小时
        latest_price = db.query(GoldPrice).filter(
            GoldPrice.period == "1h"
        ).order_by(GoldPrice.timestamp.desc()).first()
        
        if latest_price:
            end_time = latest_price.timestamp
        else:
            end_time = datetime.now()
        
        start_time = end_time - timedelta(hours=24)
        
        # 从数据库查询24小时内的1h周期数据
        gold_prices = db.query(GoldPrice).filter(
            GoldPrice.period == "1h",
            GoldPrice.timestamp >= start_time,
            GoldPrice.timestamp <= end_time
        ).order_by(GoldPrice.timestamp).all()
        
        if gold_prices:
            # 获取最新价格（收盘价）
            latest = gold_prices[-1]
            current_price = latest.close
            
            # 获取24小时前的价格（开盘价）
            price_24h_ago = gold_prices[0].open
            
            # 计算24小时涨跌额
            change = current_price - price_24h_ago
            
            # 计算24小时涨跌幅
            change_percent = (change / price_24h_ago) * 100 if price_24h_ago != 0 else 0
            
            # 计算24小时内的最高价和最低价
            high_24h = max(price.high for price in gold_prices)
            low_24h = min(price.low for price in gold_prices)
            
            return {
                "data": {
                    "price": current_price,
                    "change": change,
                    "changePercent": change_percent,
                    "open": price_24h_ago,
                    "high": high_24h,
                    "low": low_24h,
                    "close": current_price,
                    "timestamp": latest.timestamp.isoformat()
                },
                "language": lang
            }
        else:
            # 如果数据库中没有数据，从QQS API获取
            base_url = "https://api.qos.hk"
            api_key = os.getenv("QQS_API_KEY")
            
            if not api_key:
                return {
                    "error": get_text("error", lang),
                    "message": "QQS_API_KEY not found",
                    "language": lang
                }
            
            url = f"{base_url}/kline?key={api_key}"
            payload = {
                "kline_reqs": [
                    {
                        "c": "CM:XAUUSD",
                        "co": 24,      # 请求24根K线（24小时）
                        "a": 0,
                        "kt": 60     # 1h周期
                    }
                ]
            }
            
            response = requests.post(
                url,
                headers={'Content-Type': 'application/json'},
                data=json.dumps(payload)
            )
            response.raise_for_status()
            data = response.json()
            
            if "data" in data and len(data["data"]) > 0:
                gold_data = data["data"][0]
                k_data = gold_data.get('k', [])
                if k_data is None:
                    k_data = []
                
                if k_data:
                    # 获取最新价格
                    latest_item = k_data[-1]
                    current_price = float(latest_item.get('cl', 0))
                    
                    # 获取24小时前的价格
                    first_item = k_data[0]
                    price_24h_ago = float(first_item.get('o', 0))
                    
                    # 计算24小时涨跌额
                    change = current_price - price_24h_ago
                    
                    # 计算24小时涨跌幅
                    change_percent = (change / price_24h_ago) * 100 if price_24h_ago != 0 else 0
                    
                    # 计算24小时内的最高价和最低价
                    high_24h = max(float(item.get('h', 0)) for item in k_data)
                    low_24h = min(float(item.get('l', 0)) for item in k_data)
                    
                    timestamp = datetime.fromtimestamp(latest_item.get('ts', 0))
                    
                    return {
                        "data": {
                            "price": current_price,
                            "change": change,
                            "changePercent": change_percent,
                            "open": price_24h_ago,
                            "high": high_24h,
                            "low": low_24h,
                            "close": current_price,
                            "timestamp": timestamp.isoformat()
                        },
                        "language": lang
                    }
            
            return {
                "error": get_text("error", lang),
                "message": "No data available",
                "language": lang
            }
        
    except Exception as e:
        return {
            "error": get_text("error", lang),
            "message": str(e),
            "language": lang
        }
