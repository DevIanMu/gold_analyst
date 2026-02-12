from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import pandas as pd
import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import get_db
from app.models.macro_data import MacroData

load_dotenv()


def fetch_and_save_fred_data():
    """
    从FRED API获取宏观经济数据并保存到数据库
    时间范围：2024年1月1日到现在（需要2024年数据计算CPI YOY）
    按月保存月度数据，按天保存日度数据
    """
    try:
        from fredapi import Fred
        
        FRED_API_KEY = os.getenv("FRED_API_KEY")
        if not FRED_API_KEY:
            print(f"[{datetime.now()}] 未找到FRED_API_KEY，请检查.env文件")
            return
        
        fred = Fred(api_key=FRED_API_KEY)
        
        SERIES_IDS = {
            "fed_funds_rate": "FEDFUNDS",     # Effective federal funds rate
            "cpi_all_items_sa": "CPIAUCSL",   # CPI, all items, SA
            "nonfarm_payrolls": "PAYEMS",     # All Employees: Total Nonfarm, SA
            "dgs10": "DGS10",                 # 10-year nominal Treasury yield
            "dfii10": "DFII10",               # 10-year TIPS (real) yield
        }
        
        start_date = "2024-01-01"
        end_date = datetime.today().strftime("%Y-%m-%d")
        
        print(f"[{datetime.now()}] 开始从FRED API获取宏观经济数据...")
        print(f"[{datetime.now()}] 时间范围: {start_date} 至 {end_date}")
        
        # 获取美联储利率数据
        print(f"[{datetime.now()}] 获取美联储利率数据...")
        fed_funds = fred.get_series(
            SERIES_IDS["fed_funds_rate"],
            observation_start=start_date,
            observation_end=end_date
        )
        
        # 获取CPI数据
        print(f"[{datetime.now()}] 获取CPI数据...")
        cpi = fred.get_series(
            SERIES_IDS["cpi_all_items_sa"],
            observation_start=start_date,
            observation_end=end_date
        )
        
        # 获取非农就业数据
        print(f"[{datetime.now()}] 获取非农就业数据...")
        nfp = fred.get_series(
            SERIES_IDS["nonfarm_payrolls"],
            observation_start=start_date,
            observation_end=end_date
        )
        
        # 获取10年期名义国债收益率（日度数据）
        print(f"[{datetime.now()}] 获取10年期名义国债收益率...")
        dgs10 = fred.get_series(
            SERIES_IDS["dgs10"],
            observation_start=start_date,
            observation_end=end_date
        )
        
        # 获取10年期通胀保值债券收益率（日度数据）
        print(f"[{datetime.now()}] 获取10年期TIPS收益率...")
        dfii10 = fred.get_series(
            SERIES_IDS["dfii10"],
            observation_start=start_date,
            observation_end=end_date
        )
        
        # 按月重采样，取每月最后一个值（用于月度数据）
        print(f"[{datetime.now()}] 处理月度数据...")
        monthly_fed_funds = fed_funds.resample('M').last()
        monthly_cpi = cpi.resample('M').last()
        monthly_nfp = nfp.resample('M').last()
        
        # 合并月度数据
        monthly_df = pd.concat(
            [
                monthly_fed_funds.rename("rate"),
                monthly_cpi.rename("cpi"),
                monthly_nfp.rename("nonfarm_payrolls"),
            ],
            axis=1
        ).sort_index()
        
        # 计算美联储利率变化基点
        monthly_df['rate_change_bps'] = monthly_df['rate'].diff() * 100
        monthly_df['rate_change_bps'] = monthly_df['rate_change_bps'].fillna(0)
        
        # 计算CPI YOY (同比)
        monthly_df['cpi_yoy'] = (monthly_df['cpi'] / monthly_df['cpi'].shift(12) - 1) * 100
        
        # 计算非农就业变化
        monthly_df['nfp_change'] = monthly_df['nonfarm_payrolls'].diff()
        monthly_df['nfp_change'] = monthly_df['nfp_change'].fillna(0)
        
        # 准备日度数据（10年期国债收益率和TIPS收益率）
        print(f"[{datetime.now()}] 处理日度数据...")
        daily_df = pd.concat(
            [
                dgs10.rename("dgs10"),
                dfii10.rename("dfii10"),
            ],
            axis=1
        ).sort_index()
        
        # 只保留2025年及以后的数据
        monthly_df_2025 = monthly_df[monthly_df.index >= pd.Timestamp('2025-01-01')]
        daily_df_2025 = daily_df[daily_df.index >= pd.Timestamp('2025-01-01')]
        
        # 将月度数据合并到日度数据中
        # 对于每个月的所有日期，使用该月最后一天的月度数据
        merged_df = daily_df_2025.copy()
        
        # 为每个日期找到对应的月度数据
        for date in merged_df.index:
            # 找到当月最后一天
            month_end = date + pd.offsets.MonthEnd(0)
            # 尝试找到当月或前几个月的月度数据
            found = False
            for i in range(12):
                current_month_end = month_end - pd.offsets.MonthEnd(i)
                if current_month_end in monthly_df_2025.index:
                    merged_df.loc[date, 'rate'] = monthly_df_2025.loc[current_month_end, 'rate']
                    # 只有当日期是当月最后一天时，才使用该月的基点变化
                    if date == current_month_end:
                        merged_df.loc[date, 'rate_change_bps'] = monthly_df_2025.loc[current_month_end, 'rate_change_bps']
                    else:
                        merged_df.loc[date, 'rate_change_bps'] = 0
                    merged_df.loc[date, 'cpi'] = monthly_df_2025.loc[current_month_end, 'cpi']
                    merged_df.loc[date, 'cpi_yoy'] = monthly_df_2025.loc[current_month_end, 'cpi_yoy']
                    # 只有当日期是当月最后一天时，才使用该月的非农就业变化
                    if date == current_month_end:
                        merged_df.loc[date, 'nfp_change'] = monthly_df_2025.loc[current_month_end, 'nfp_change']
                    else:
                        merged_df.loc[date, 'nfp_change'] = 0
                    merged_df.loc[date, 'nonfarm_payrolls'] = monthly_df_2025.loc[current_month_end, 'nonfarm_payrolls']
                    found = True
                    break
            if not found:
                # 如果没有找到月度数据，使用默认值
                merged_df.loc[date, 'rate'] = 0
                merged_df.loc[date, 'rate_change_bps'] = 0
                merged_df.loc[date, 'cpi'] = 0
                merged_df.loc[date, 'cpi_yoy'] = 0
                merged_df.loc[date, 'nonfarm_payrolls'] = 0
                merged_df.loc[date, 'nfp_change'] = 0
        
        # 保存到数据库
        db = next(get_db())
        
        try:
            saved_count = 0
            
            # 保存美联储利率数据
            for idx, row in merged_df.iterrows():
                if pd.notna(row['rate']) and row['rate'] > 0:
                    timestamp = idx.to_pydatetime()
                    
                    existing = db.query(MacroData).filter(
                        MacroData.data_type == "fed_funds_rate",
                        MacroData.timestamp == timestamp
                    ).first()
                    
                    if not existing:
                        macro_data = MacroData(
                            data_type="fed_funds_rate",
                            timestamp=timestamp,
                            value=float(row['rate']),
                            change=float(row['rate_change_bps']),
                            change_percent=None
                        )
                        db.add(macro_data)
                        saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条美联储利率数据")
            
            # 保存CPI数据
            saved_count = 0
            for idx, row in merged_df.iterrows():
                if pd.notna(row['cpi']) and row['cpi'] > 0:
                    timestamp = idx.to_pydatetime()
                    
                    existing = db.query(MacroData).filter(
                        MacroData.data_type == "cpi",
                        MacroData.timestamp == timestamp
                    ).first()
                    
                    if not existing:
                        macro_data = MacroData(
                            data_type="cpi",
                            timestamp=timestamp,
                            value=float(row['cpi']),
                            change=float(row['cpi_yoy']),
                            change_percent=None
                        )
                        db.add(macro_data)
                        saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条CPI数据")
            
            # 保存非农就业数据
            saved_count = 0
            for idx, row in merged_df.iterrows():
                if pd.notna(row['nonfarm_payrolls']) and row['nonfarm_payrolls'] > 0:
                    timestamp = idx.to_pydatetime()
                    
                    existing = db.query(MacroData).filter(
                        MacroData.data_type == "nonfarm_payrolls",
                        MacroData.timestamp == timestamp
                    ).first()
                    
                    if not existing:
                        macro_data = MacroData(
                            data_type="nonfarm_payrolls",
                            timestamp=timestamp,
                            value=float(row['nonfarm_payrolls']),
                            change=float(row['nfp_change']),
                            change_percent=None
                        )
                        db.add(macro_data)
                        saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条非农就业数据")
            
            # 保存10年期名义国债收益率
            saved_count = 0
            for idx, row in merged_df.iterrows():
                if pd.notna(row['dgs10']) and row['dgs10'] > 0:
                    timestamp = idx.to_pydatetime()
                    
                    existing = db.query(MacroData).filter(
                        MacroData.data_type == "dgs10",
                        MacroData.timestamp == timestamp
                    ).first()
                    
                    if not existing:
                        macro_data = MacroData(
                            data_type="dgs10",
                            timestamp=timestamp,
                            value=float(row['dgs10']),
                            change=None,
                            change_percent=None
                        )
                        db.add(macro_data)
                        saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条10年期名义国债收益率数据")
            
            # 保存10年期TIPS收益率
            saved_count = 0
            for idx, row in merged_df.iterrows():
                if pd.notna(row['dfii10']) and row['dfii10'] > 0:
                    timestamp = idx.to_pydatetime()
                    
                    existing = db.query(MacroData).filter(
                        MacroData.data_type == "dfii10",
                        MacroData.timestamp == timestamp
                    ).first()
                    
                    if not existing:
                        macro_data = MacroData(
                            data_type="dfii10",
                            timestamp=timestamp,
                            value=float(row['dfii10']),
                            change=None,
                            change_percent=None
                        )
                        db.add(macro_data)
                        saved_count += 1
            
            print(f"[{datetime.now()}] 成功保存{saved_count}条10年期TIPS收益率数据")
            
            db.commit()
            print(f"[{datetime.now()}] 宏观经济数据抓取完成并保存到数据库")
            
        except Exception as e:
            db.rollback()
            print(f"[{datetime.now()}] 保存数据时出错: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            db.close()
            
    except Exception as e:
        print(f"[{datetime.now()}] 获取宏观经济数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    fetch_and_save_fred_data()
