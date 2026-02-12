import requests
from datetime import datetime
from typing import Dict, List, Optional
import re
from app.database import SessionLocal
from app.models.cot_report import COTReport


def fetch_and_parse_cot_data():
    """从CFTC官网下载COT报告数据并解析"""
    url = "https://www.cftc.gov/dea/options/other_lof.htm"
    
    try:
        print(f"[{datetime.now()}] 开始下载COT数据...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        content = response.content.decode('iso-8859-1', errors='ignore')
        
        data_list = []
        
        gold_pattern = r'GOLD\s*-\s*([^\n]+)\s+Code-(\d+)\s+Disaggregated Commitments of Traders.*?([A-Za-z]+\s+\d{1,2},\s+\d{4})'
        
        gold_match = re.search(gold_pattern, content, re.DOTALL)
        
        if not gold_match:
            print(f"[{datetime.now()}] 未找到GOLD数据")
            return None
        
        commodity = gold_match.group(1).strip()
        code = gold_match.group(2)
        report_date_str = gold_match.group(3)
        
        try:
            report_date = datetime.strptime(report_date_str, '%B %d, %Y')
        except ValueError:
            print(f"[{datetime.now()}] 无法解析日期: {report_date_str}")
            return None
        
        exchange_pattern = r'NEW YORK MERCANTILE EXCHANGE|COMMODITY EXCHANGE INC'
        exchange_match = re.search(exchange_pattern, content)
        exchange = exchange_match.group(0) if exchange_match else ''
        
        gold_start = gold_match.start()
        
        gold_section = content[gold_start:gold_start+5000]
        
        all_pattern = r'All\s*:\s*([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)[\s:]+([\d,]+)'
        
        all_match = re.search(all_pattern, gold_section)
        
        if not all_match:
            print(f"[{datetime.now()}] 未找到GOLD对应的All数据行")
            return None
        
        groups = all_match.groups()
        
        data = {
            'date': report_date,
            'code': code,
            'commodity': commodity,
            'exchange': exchange,
            'open_interest': parse_number(groups[0]),
            'producer_merchant_long': parse_number(groups[1]),
            'producer_merchant_short': parse_number(groups[2]),
            'swap_dealer_long': parse_number(groups[3]),
            'swap_dealer_short': parse_number(groups[4]),
            'swap_dealer_spreading': parse_number(groups[5]),
            'managed_money_long': parse_number(groups[6]),
            'managed_money_short': parse_number(groups[7]),
            'managed_money_spreading': parse_number(groups[8]),
            'other_reportables_long': parse_number(groups[9]),
            'other_reportables_short': parse_number(groups[10]),
            'other_reportables_spreading': parse_number(groups[11]),
            'nonreportable_long': parse_number(groups[12]),
            'nonreportable_short': parse_number(groups[13]),
            'commercial_long': None,
            'commercial_short': None
        }
        
        if data['producer_merchant_long'] is not None and data['swap_dealer_long'] is not None:
            data['commercial_long'] = data['producer_merchant_long'] + data['swap_dealer_long']
        
        if data['producer_merchant_short'] is not None and data['swap_dealer_short'] is not None:
            data['commercial_short'] = data['producer_merchant_short'] + data['swap_dealer_short']
        
        data_list.append(data)
        
        print(f"[{datetime.now()}] COT数据下载完成，共{len(data_list)}条有效数据")
        return data_list
        
    except requests.RequestException as e:
        print(f"[{datetime.now()}] 下载COT数据失败: {str(e)}")
        return None
    except Exception as e:
        print(f"[{datetime.now()}] 解析COT数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def parse_number(text: str) -> Optional[int]:
    """解析数字字符串"""
    if not text:
        return None
    
    text = text.strip().replace(',', '')
    
    try:
        return int(text)
    except ValueError:
        return None


def save_cot_data_to_db(data_list: List[Dict]) -> bool:
    """将COT数据保存到数据库"""
    if not data_list:
        print(f"[{datetime.now()}] 没有数据需要保存")
        return False
    
    db = SessionLocal()
    try:
        saved_count = 0
        updated_count = 0
        
        for data in data_list:
            existing = db.query(COTReport).filter(
                COTReport.report_date == data['date']
            ).first()
            
            if existing:
                existing.producer_merchant_open_interest = data['open_interest']
                existing.producer_merchant_long = data['producer_merchant_long']
                existing.producer_merchant_short = data['producer_merchant_short']
                existing.swap_dealers_open_interest = data['open_interest']
                existing.swap_dealers_long = data['swap_dealer_long']
                existing.swap_dealers_short = data['swap_dealer_short']
                existing.managed_money_open_interest = data['open_interest']
                existing.managed_money_long = data['managed_money_long']
                existing.managed_money_short = data['managed_money_short']
                existing.other_reportables_open_interest = data['open_interest']
                existing.other_reportables_long = data['other_reportables_long']
                existing.other_reportables_short = data['other_reportables_short']
                existing.nonreportable_open_interest = data['open_interest']
                existing.nonreportable_long = data['nonreportable_long']
                existing.nonreportable_short = data['nonreportable_short']
                existing.commercial_long = data['commercial_long']
                existing.commercial_short = data['commercial_short']
                existing.commercial_net = data['commercial_long'] - data['commercial_short'] if data['commercial_long'] is not None and data['commercial_short'] is not None else None
                existing.all_long = data['producer_merchant_long'] + data['swap_dealer_long'] + data['managed_money_long'] + data['other_reportables_long'] + data['nonreportable_long'] if all([data['producer_merchant_long'], data['swap_dealer_long'], data['managed_money_long'], data['other_reportables_long'], data['nonreportable_long']]) else None
                existing.all_short = data['producer_merchant_short'] + data['swap_dealer_short'] + data['managed_money_short'] + data['other_reportables_short'] + data['nonreportable_short'] if all([data['producer_merchant_short'], data['swap_dealer_short'], data['managed_money_short'], data['other_reportables_short'], data['nonreportable_short']]) else None
                existing.all_open_interest = data['open_interest']
                updated_count += 1
            else:
                commercial_net = data['commercial_long'] - data['commercial_short'] if data['commercial_long'] is not None and data['commercial_short'] is not None else None
                all_long = data['producer_merchant_long'] + data['swap_dealer_long'] + data['managed_money_long'] + data['other_reportables_long'] + data['nonreportable_long'] if all([data['producer_merchant_long'], data['swap_dealer_long'], data['managed_money_long'], data['other_reportables_long'], data['nonreportable_long']]) else None
                all_short = data['producer_merchant_short'] + data['swap_dealer_short'] + data['managed_money_short'] + data['other_reportables_short'] + data['nonreportable_short'] if all([data['producer_merchant_short'], data['swap_dealer_short'], data['managed_money_short'], data['other_reportables_short'], data['nonreportable_short']]) else None
                
                cot_report = COTReport(
                    report_date=data['date'],
                    producer_merchant_open_interest=data['open_interest'],
                    producer_merchant_long=data['producer_merchant_long'],
                    producer_merchant_short=data['producer_merchant_short'],
                    swap_dealers_open_interest=data['open_interest'],
                    swap_dealers_long=data['swap_dealer_long'],
                    swap_dealers_short=data['swap_dealer_short'],
                    managed_money_open_interest=data['open_interest'],
                    managed_money_long=data['managed_money_long'],
                    managed_money_short=data['managed_money_short'],
                    other_reportables_open_interest=data['open_interest'],
                    other_reportables_long=data['other_reportables_long'],
                    other_reportables_short=data['other_reportables_short'],
                    nonreportable_open_interest=data['open_interest'],
                    nonreportable_long=data['nonreportable_long'],
                    nonreportable_short=data['nonreportable_short'],
                    commercial_long=data['commercial_long'],
                    commercial_short=data['commercial_short'],
                    commercial_net=commercial_net,
                    all_long=all_long,
                    all_short=all_short,
                    all_open_interest=data['open_interest']
                )
                db.add(cot_report)
                saved_count += 1
        
        db.commit()
        print(f"[{datetime.now()}] COT数据保存成功，新增{saved_count}条，更新{updated_count}条")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 保存COT数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def fetch_and_save_cot_holdings():
    """下载并保存COT持仓数据"""
    data_list = fetch_and_parse_cot_data()
    if data_list:
        return save_cot_data_to_db(data_list)
    return False
