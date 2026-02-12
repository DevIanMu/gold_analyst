from sqlalchemy.orm import Session
from datetime import datetime
import requests
import csv
import io
from app.database import get_db
from app.models.gld_holdings import GLDHolding


def fetch_and_parse_gld_data():
    """
    从SPDR官网下载GLD CSV数据并解析
    """
    url = "https://www.spdrgoldshares.com/assets/dynamic/GLD/GLD_US_archive_EN.csv"
    
    try:
        print(f"[{datetime.now()}] 开始下载GLD数据...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        csv_content = response.content.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        
        data_list = []
        skipped_count = 0
        
        for row in csv_reader:
            date_str = row.get('Date', '').strip()
            
            if not date_str:
                continue
            
            try:
                date_obj = datetime.strptime(date_str, '%d-%b-%y')
            except ValueError:
                try:
                    date_obj = datetime.strptime(date_str, '%d-%b-%Y')
                except ValueError:
                    try:
                        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    except ValueError:
                        print(f"[{datetime.now()}] 无法解析日期: {date_str}")
                        continue
            
            gld_close = row.get(' GLD Close', '').strip()
            
            if gld_close.upper() == 'HOLIDAY':
                skipped_count += 1
                continue
            
            def parse_float(value):
                if not value or value.strip() == '':
                    return None
                try:
                    return float(value.replace(',', ''))
                except (ValueError, AttributeError):
                    return None
            
            data = {
                'date': date_obj,
                'gld_close': parse_float(row.get(' GLD Close')),
                'nav_per_gld_in_gold': parse_float(row.get(' NAV per GLD in Gold')),
                'nav_share_1030am': parse_float(row.get(' NAV/share at 10.30 a.m. NYT')),
                'indicative_price_415pm': parse_float(row.get(' Indicative Price of GLD at 4.15 p.m. NYT')),
                'bid_ask_midpoint_415pm': parse_float(row.get(' Mid point of bid/ask spread at 4.15 p.m. NYT#')),
                'premium_discount': parse_float(row.get(' Premium/Discount of GLD mid point v Indicative Value of GLD at 4.15 p.m. NYT')),
                'daily_share_volume': parse_float(row.get(' Daily Share Volume')),
                'total_nav_ounces': parse_float(row.get(' Total Net Asset Value Ounces in the Trust as at 4.15 p.m. NYT')),
                'total_nav_tonnes': parse_float(row.get(' Total Net Asset Value Tonnes in the Trust as at 4.15 p.m. NYT')),
                'total_nav_value': parse_float(row.get(' Total Net Asset Value in the Trust'))
            }
            
            data_list.append(data)
        
        print(f"[{datetime.now()}] GLD数据下载完成，共{len(data_list)}条有效数据，跳过{skipped_count}条节假日数据")
        return data_list
        
    except requests.RequestException as e:
        print(f"[{datetime.now()}] 下载GLD数据失败: {str(e)}")
        return None
    except Exception as e:
        print(f"[{datetime.now()}] 解析GLD数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def save_gld_data_to_db(data_list):
    """
    将GLD数据保存到数据库
    """
    db = next(get_db())
    
    try:
        saved_count = 0
        updated_count = 0
        
        for data in data_list:
            date = data['date']
            
            existing = db.query(GLDHolding).filter(
                GLDHolding.date == date
            ).first()
            
            if existing:
                existing.gld_close = data['gld_close']
                existing.nav_per_gld_in_gold = data['nav_per_gld_in_gold']
                existing.nav_share_1030am = data['nav_share_1030am']
                existing.indicative_price_415pm = data['indicative_price_415pm']
                existing.bid_ask_midpoint_415pm = data['bid_ask_midpoint_415pm']
                existing.premium_discount = data['premium_discount']
                existing.daily_share_volume = data['daily_share_volume']
                existing.total_nav_ounces = data['total_nav_ounces']
                existing.total_nav_tonnes = data['total_nav_tonnes']
                existing.total_nav_value = data['total_nav_value']
                updated_count += 1
            else:
                gld_holding = GLDHolding(
                    date=data['date'],
                    gld_close=data['gld_close'],
                    nav_per_gld_in_gold=data['nav_per_gld_in_gold'],
                    nav_share_1030am=data['nav_share_1030am'],
                    indicative_price_415pm=data['indicative_price_415pm'],
                    bid_ask_midpoint_415pm=data['bid_ask_midpoint_415pm'],
                    premium_discount=data['premium_discount'],
                    daily_share_volume=data['daily_share_volume'],
                    total_nav_ounces=data['total_nav_ounces'],
                    total_nav_tonnes=data['total_nav_tonnes'],
                    total_nav_value=data['total_nav_value']
                )
                db.add(gld_holding)
                saved_count += 1
        
        db.commit()
        print(f"[{datetime.now()}] GLD数据保存完成，新增{saved_count}条，更新{updated_count}条")
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 保存GLD数据到数据库时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def fetch_and_save_gld_holdings():
    """
    下载并保存GLD持仓数据的主函数
    """
    data_list = fetch_and_parse_gld_data()
    
    if data_list:
        save_gld_data_to_db(data_list)
        return True
    else:
        print(f"[{datetime.now()}] 未获取到GLD数据")
        return False
