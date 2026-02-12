from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import requests
import json
import os
from dotenv import load_dotenv
from app.database import get_db
from app.models.gold_price import GoldPrice
from app.models.technical_indicators import TechnicalIndicator
from app.utils.indicators import TechnicalIndicators

# 加载.env文件
load_dotenv()


def calculate_and_save_technical_indicators():
    """
    计算技术指标并保存到数据库
    """
    # 获取数据库会话
    db = next(get_db())
    
    try:
        # 计算各个周期的技术指标
        periods = ["1h", "1d"]
        
        for period in periods:
            # 获取该周期的黄金价格数据
            gold_prices = db.query(GoldPrice).filter(
                GoldPrice.period == period
            ).order_by(GoldPrice.timestamp).all()
            
            if len(gold_prices) < 60:  # 确保有足够的数据计算指标
                print(f"[{datetime.now()}] {period}周期数据不足，无法计算技术指标")
                continue
            
            # 转换价格数据格式
            price_data = [
                {
                    "open": p.open,
                    "high": p.high,
                    "low": p.low,
                    "close": p.close
                }
                for p in gold_prices
            ]
            
            # 计算技术指标
            indicators = TechnicalIndicators.calculate_indicators_from_prices(price_data)
            
            # 保存技术指标到数据库
            saved_count = 0
            updated_count = 0
            
            for i, price in enumerate(gold_prices):
                timestamp = price.timestamp
                
                # 保存MACD
                if i < len(indicators["MACD"]):
                    macd_value = indicators["MACD"][i]
                    if macd_value and not all(v is None for v in macd_value.values()):
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "MACD"
                        ).first()
                        
                        if existing:
                            existing.value = macd_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="MACD",
                                period=period,
                                value=macd_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
                
                # 保存RSI
                if i < len(indicators["RSI"]):
                    rsi_value = indicators["RSI"][i]
                    if rsi_value and rsi_value["rsi"] is not None:
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "RSI"
                        ).first()
                        
                        if existing:
                            existing.value = rsi_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="RSI",
                                period=period,
                                value=rsi_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
                
                # 保存KDJ
                if i < len(indicators["KDJ"]):
                    kdj_value = indicators["KDJ"][i]
                    if kdj_value and not all(v is None for v in kdj_value.values()):
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "KDJ"
                        ).first()
                        
                        if existing:
                            existing.value = kdj_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="KDJ",
                                period=period,
                                value=kdj_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
                
                # 保存MA5
                if i < len(indicators["MA5"]):
                    ma5_value = indicators["MA5"][i]
                    if ma5_value and ma5_value["ma"] is not None:
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "MA5"
                        ).first()
                        
                        if existing:
                            existing.value = ma5_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="MA5",
                                period=period,
                                value=ma5_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
                
                # 保存MA10
                if i < len(indicators["MA10"]):
                    ma10_value = indicators["MA10"][i]
                    if ma10_value and ma10_value["ma"] is not None:
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "MA10"
                        ).first()
                        
                        if existing:
                            existing.value = ma10_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="MA10",
                                period=period,
                                value=ma10_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
                
                # 保存MA60
                if i < len(indicators["MA60"]):
                    ma60_value = indicators["MA60"][i]
                    if ma60_value and ma60_value["ma"] is not None:
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.timestamp == timestamp,
                            TechnicalIndicator.period == period,
                            TechnicalIndicator.indicator_type == "MA60"
                        ).first()
                        
                        if existing:
                            existing.value = ma60_value
                            updated_count += 1
                        else:
                            technical_indicator = TechnicalIndicator(
                                timestamp=timestamp,
                                indicator_type="MA60",
                                period=period,
                                value=ma60_value
                            )
                            db.add(technical_indicator)
                            saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条{period}周期技术指标数据，更新{updated_count}条")
        
        # 提交事务
        db.commit()
        print(f"[{datetime.now()}] 技术指标计算完成并保存到数据库")
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 计算技术指标时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def fetch_and_save_gold_price():
    """
    从QQS API抓取黄金价格数据并保存到数据库
    """
    # 获取数据库会话
    db = next(get_db())
    
    try:
        # QQS API配置
        base_url = "https://api.qos.hk"
        api_key = os.getenv("QQS_API_KEY")
        
        if not api_key:
            print(f"[{datetime.now()}] 未找到QQS_API_KEY，请检查.env文件")
            return
        
        # K线类型映射
        kline_types = {
            "1h": 60,    # hour1
            "1d": 1001   # day
        }
        
        # 抓取1h周期数据（近72h）
        url_1h = f"{base_url}/kline?key={api_key}"
        payload_1h = {
            "kline_reqs": [
                {
                    "c": "CM:XAUUSD",  # 黄金的代码
                    "co": 72,           # 请求72根K线
                    "a": 0,             # 不复权
                    "kt": 60            # 1h周期
                }
            ]
        }
        
        response_1h = requests.post(
            url_1h,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload_1h)
        )
        response_1h.raise_for_status()
        data_1h = response_1h.json()
        
        # 处理并保存1h数据
        if "data" in data_1h and len(data_1h["data"]) > 0:
            gold_data = data_1h["data"][0]
            k_data = gold_data.get('k', [])
            if k_data is None:
                k_data = []
            
            saved_count = 0
            for item in k_data:
                # QQS API使用ts字段作为时间戳（秒级）
                ts = item.get('ts', 0)
                if ts <= 0:
                    continue
                
                timestamp = datetime.fromtimestamp(ts)
                
                # 只保存2025年之后的数据
                if timestamp < datetime(2025, 1, 1):
                    continue
                
                # 检查是否已存在相同时间和周期的数据
                existing = db.query(GoldPrice).filter(
                    GoldPrice.timestamp == timestamp,
                    GoldPrice.period == "1h"
                ).first()
                
                if not existing:
                    try:
                        # QQS API使用cl字段作为收盘价
                        gold_price = GoldPrice(
                            timestamp=timestamp,
                            period="1h",
                            open=float(item.get('o', '0')),
                            high=float(item.get('h', '0')),
                            low=float(item.get('l', '0')),
                            close=float(item.get('cl', '0')),
                            volume=float(item.get('v', '0')) if item.get('v') is not None else None
                        )
                        db.add(gold_price)
                        saved_count += 1
                    except (ValueError, TypeError) as e:
                        print(f"[{datetime.now()}] 数据转换失败: {e}, 数据: {item}")
            
            print(f"[{datetime.now()}] 成功抓取并保存{saved_count}条1h数据")
        else:
            print(f"[{datetime.now()}] 1h数据获取失败或为空")
        
        # 抓取1d周期数据（2025.01.01至今）
        url_1d = f"{base_url}/kline?key={api_key}"
        payload_1d = {
            "kline_reqs": [
                {
                    "c": "CM:XAUUSD",
                    "co": 365,          # 请求365根K线（约一年数据）
                    "a": 0,
                    "kt": 1001          # 日线周期
                }
            ]
        }
        
        response_1d = requests.post(
            url_1d,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload_1d)
        )
        response_1d.raise_for_status()
        data_1d = response_1d.json()
        
        # 处理并保存1d数据
        if "data" in data_1d and len(data_1d["data"]) > 0:
            gold_data = data_1d["data"][0]
            k_data = gold_data.get('k', [])
            if k_data is None:
                k_data = []
            
            saved_count = 0
            for item in k_data:
                # QQS API使用ts字段作为时间戳（秒级）
                ts = item.get('ts', 0)
                if ts <= 0:
                    continue
                
                timestamp = datetime.fromtimestamp(ts)
                
                # 只保存2025年之后的数据
                if timestamp < datetime(2025, 1, 1):
                    continue
                
                # 检查是否已存在相同时间和周期的数据
                existing = db.query(GoldPrice).filter(
                    GoldPrice.timestamp == timestamp,
                    GoldPrice.period == "1d"
                ).first()
                
                if not existing:
                    try:
                        # QQS API使用cl字段作为收盘价
                        gold_price = GoldPrice(
                            timestamp=timestamp,
                            period="1d",
                            open=float(item.get('o', '0')),
                            high=float(item.get('h', '0')),
                            low=float(item.get('l', '0')),
                            close=float(item.get('cl', '0')),
                            volume=float(item.get('v', '0')) if item.get('v') is not None else None
                        )
                        db.add(gold_price)
                        saved_count += 1
                    except (ValueError, TypeError) as e:
                        print(f"[{datetime.now()}] 数据转换失败: {e}, 数据: {item}")
            
            print(f"[{datetime.now()}] 成功抓取并保存{saved_count}条1d数据")
        else:
            print(f"[{datetime.now()}] 1d数据获取失败或为空")
        
        # 提交事务
        db.commit()
        print(f"[{datetime.now()}] 黄金价格数据抓取完成并保存到数据库")
        
        # 计算技术指标
        calculate_and_save_technical_indicators()
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 抓取黄金价格数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
