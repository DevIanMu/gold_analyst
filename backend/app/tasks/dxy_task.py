from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import requests
import json
import os
from dotenv import load_dotenv
from app.database import get_db
from app.models.macro_data import MacroData

load_dotenv()


def fetch_and_save_dxy_index():
    """
    从QQS API抓取美元指数数据并保存到数据库
    """
    db = next(get_db())
    
    try:
        base_url = "https://api.qos.hk"
        api_key = os.getenv("QQS_API_KEY")
        
        if not api_key:
            print(f"[{datetime.now()}] 未找到QQS_API_KEY，请检查.env文件")
            return
        
        # 抓取1h周期数据（近72h）
        url_1h = f"{base_url}/kline?key={api_key}"
        payload_1h = {
            "kline_reqs": [
                {
                    "c": "IX:DXY",  # 美元指数的代码
                    "co": 72,         # 请求72根K线
                    "a": 0,           # 不复权
                    "kt": 60          # 1h周期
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
            dxy_data = data_1h["data"][0]
            k_data = dxy_data.get('k', [])
            if k_data is None:
                k_data = []
            
            saved_count = 0
            for item in k_data:
                ts = item.get('ts', 0)
                if ts <= 0:
                    continue
                
                timestamp = datetime.fromtimestamp(ts)
                
                if timestamp < datetime(2025, 1, 1):
                    continue
                
                existing = db.query(MacroData).filter(
                    MacroData.data_type == "dxy_1h",
                    MacroData.timestamp == timestamp
                ).first()
                
                if not existing:
                    try:
                        close_price = float(item.get('cl', '0'))
                        open_price = float(item.get('o', '0'))
                        
                        macro_data = MacroData(
                            data_type="dxy_1h",
                            timestamp=timestamp,
                            value=close_price,
                            change=close_price - open_price,
                            change_percent=((close_price - open_price) / open_price * 100) if open_price != 0 else None
                        )
                        db.add(macro_data)
                        saved_count += 1
                    except (ValueError, TypeError) as e:
                        print(f"[{datetime.now()}] 数据转换失败: {e}, 数据: {item}")
            
            print(f"[{datetime.now()}] 成功抓取并保存{saved_count}条美元指数1h数据")
        else:
            print(f"[{datetime.now()}] 美元指数1h数据获取失败或为空")
        
        # 抓取1d周期数据（近1年）
        url_1d = f"{base_url}/kline?key={api_key}"
        payload_1d = {
            "kline_reqs": [
                {
                    "c": "IX:DXY",
                    "co": 365,         # 请求365根K线（约一年数据）
                    "a": 0,
                    "kt": 1001         # 日线周期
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
            dxy_data = data_1d["data"][0]
            k_data = dxy_data.get('k', [])
            if k_data is None:
                k_data = []
            
            saved_count = 0
            for item in k_data:
                ts = item.get('ts', 0)
                if ts <= 0:
                    continue
                
                timestamp = datetime.fromtimestamp(ts)
                
                if timestamp < datetime(2025, 1, 1):
                    continue
                
                existing = db.query(MacroData).filter(
                    MacroData.data_type == "dxy_1d",
                    MacroData.timestamp == timestamp
                ).first()
                
                if not existing:
                    try:
                        close_price = float(item.get('cl', '0'))
                        open_price = float(item.get('o', '0'))
                        
                        macro_data = MacroData(
                            data_type="dxy_1d",
                            timestamp=timestamp,
                            value=close_price,
                            change=close_price - open_price,
                            change_percent=((close_price - open_price) / open_price * 100) if open_price != 0 else None
                        )
                        db.add(macro_data)
                        saved_count += 1
                    except (ValueError, TypeError) as e:
                        print(f"[{datetime.now()}] 数据转换失败: {e}, 数据: {item}")
            
            print(f"[{datetime.now()}] 成功抓取并保存{saved_count}条美元指数1d数据")
        else:
            print(f"[{datetime.now()}] 美元指数1d数据获取失败或为空")
        
        db.commit()
        print(f"[{datetime.now()}] 美元指数数据抓取完成并保存到数据库")
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 抓取美元指数数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
