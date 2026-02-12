from sqlalchemy.orm import Session
from datetime import datetime
import requests
import xml.etree.ElementTree as ET
import re
from app.database import get_db
from app.models.iau_holdings import IAUHolding


def fetch_and_parse_iau_data():
    """
    从iShares官网下载IAU XLS数据并解析
    """
    url = "https://www.ishares.com/us/products/239561/ishares-gold-trust-fund/1521942788811.ajax?fileType=xls&fileName=iShares-Gold-Trust_fund&dataType=fund"
    
    try:
        print(f"[{datetime.now()}] 开始下载IAU数据...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        content = response.content
        
        if content.startswith(b'\xef\xbb\xbf'):
            content = content[3:]
        
        if content.startswith(b'\xef\xbb\xbf'):
            content = content[3:]
        
        xml_str = content.decode('utf-8')
        
        xml_str = re.sub(r'&(?!(?:amp|lt|gt|quot|apos);)', '&amp;', xml_str)
        
        root = ET.fromstring(xml_str)
        
        ns = {'ss': 'urn:schemas-microsoft-com:office:spreadsheet'}
        
        worksheets = root.findall('.//ss:Worksheet', ns)
        
        historical_ws = None
        for ws in worksheets:
            name = ws.get('{urn:schemas-microsoft-com:office:spreadsheet}Name')
            if name and 'historical' in name.lower():
                historical_ws = ws
                break
        
        if not historical_ws:
            print(f"[{datetime.now()}] 未找到historical sheet")
            return None
        
        table = historical_ws.find('.//ss:Table', ns)
        if table is None:
            print(f"[{datetime.now()}] 未找到table")
            return None
        
        rows = table.findall('.//ss:Row', ns)
        
        data_list = []
        
        for row in rows:
            cells = row.findall('.//ss:Cell', ns)
            
            if len(cells) < 4:
                continue
            
            def get_cell_text(cell):
                data = cell.find('.//ss:Data', ns)
                if data is not None:
                    text = data.text if data.text else ''
                    return text.strip()
                return None
            
            as_of = get_cell_text(cells[0])
            nav_per_share = get_cell_text(cells[1])
            ex_dividends = get_cell_text(cells[2])
            shares_outstanding = get_cell_text(cells[3])
            
            if not as_of or as_of == 'As Of':
                continue
            
            try:
                date_obj = datetime.strptime(as_of, '%b %d, %Y')
            except ValueError:
                try:
                    date_obj = datetime.strptime(as_of, '%Y-%m-%d')
                except ValueError:
                    print(f"[{datetime.now()}] 无法解析日期: {as_of}")
                    continue
            
            def parse_float(value):
                if not value or value == '--':
                    return None
                try:
                    return float(value.replace(',', ''))
                except (ValueError, AttributeError):
                    return None
            
            nav_per_share_float = parse_float(nav_per_share)
            ex_dividends_float = parse_float(ex_dividends)
            shares_outstanding_float = parse_float(shares_outstanding)
            
            total_nav = None
            if nav_per_share_float is not None and shares_outstanding_float is not None:
                total_nav = nav_per_share_float * shares_outstanding_float
            
            data = {
                'date': date_obj,
                'nav_per_share': nav_per_share_float,
                'ex_dividends': ex_dividends_float,
                'shares_outstanding': shares_outstanding_float,
                'total_nav': total_nav
            }
            
            data_list.append(data)
        
        print(f"[{datetime.now()}] IAU数据下载完成，共{len(data_list)}条有效数据")
        return data_list
        
    except requests.RequestException as e:
        print(f"[{datetime.now()}] 下载IAU数据失败: {str(e)}")
        return None
    except Exception as e:
        print(f"[{datetime.now()}] 解析IAU数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def save_iau_data_to_db(data_list):
    """
    将IAU数据保存到数据库
    """
    db = next(get_db())
    
    try:
        saved_count = 0
        updated_count = 0
        
        for data in data_list:
            date = data['date']
            
            existing = db.query(IAUHolding).filter(
                IAUHolding.date == date
            ).first()
            
            if existing:
                existing.nav_per_share = data['nav_per_share']
                existing.ex_dividends = data['ex_dividends']
                existing.shares_outstanding = data['shares_outstanding']
                existing.total_nav = data['total_nav']
                updated_count += 1
            else:
                iau_holding = IAUHolding(
                    date=data['date'],
                    nav_per_share=data['nav_per_share'],
                    ex_dividends=data['ex_dividends'],
                    shares_outstanding=data['shares_outstanding'],
                    total_nav=data['total_nav']
                )
                db.add(iau_holding)
                saved_count += 1
        
        db.commit()
        print(f"[{datetime.now()}] IAU数据保存完成，新增{saved_count}条，更新{updated_count}条")
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 保存IAU数据到数据库时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def fetch_and_save_iau_holdings():
    """
    下载并保存IAU持仓数据的主函数
    """
    data_list = fetch_and_parse_iau_data()
    
    if data_list:
        save_iau_data_to_db(data_list)
        return True
    else:
        print(f"[{datetime.now()}] 未获取到IAU数据")
        return False
