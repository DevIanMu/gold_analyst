from sqlalchemy.orm import Session
from datetime import datetime
import requests
import pandas as pd
from app.database import get_db
from app.models.gpr_data import GPRData


def fetch_and_parse_gpr_data():
    """
    从GPR官网下载XLS数据并解析
    """
    url = "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls"
    
    try:
        print(f"[{datetime.now()}] 开始下载GPR数据...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        import io
        content = io.BytesIO(response.content)
        
        df = pd.read_excel(content, engine='xlrd')
        
        if 'month' not in df.columns or 'GPR' not in df.columns:
            print(f"[{datetime.now()}] GPR数据格式不符合预期，缺少必要的列")
            return None
        
        df['month'] = pd.to_datetime(df['month'])
        
        df = df.dropna(subset=['month', 'GPR'])
        
        df = df.sort_values('month', ascending=False)
        
        twenty_years_ago = datetime.now() - pd.DateOffset(years=20)
        df_filtered = df[df['month'] >= twenty_years_ago]
        
        data_list = []
        for _, row in df_filtered.iterrows():
            data = {
                'month': row['month'],
                'gpr': float(row['GPR']) if pd.notna(row['GPR']) else None
            }
            data_list.append(data)
        
        print(f"[{datetime.now()}] GPR数据下载完成，共{len(data_list)}条有效数据（近20年）")
        return data_list
        
    except requests.RequestException as e:
        print(f"[{datetime.now()}] 下载GPR数据失败: {str(e)}")
        return None
    except Exception as e:
        print(f"[{datetime.now()}] 解析GPR数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def save_gpr_data_to_db(data_list):
    """
    将GPR数据保存到数据库
    """
    db = next(get_db())
    
    try:
        saved_count = 0
        updated_count = 0
        
        for data in data_list:
            month = data['month']
            
            existing = db.query(GPRData).filter(
                GPRData.month == month
            ).first()
            
            if existing:
                existing.gpr = data['gpr']
                updated_count += 1
            else:
                gpr_data = GPRData(
                    month=data['month'],
                    gpr=data['gpr']
                )
                db.add(gpr_data)
                saved_count += 1
        
        db.commit()
        print(f"[{datetime.now()}] GPR数据保存完成，新增{saved_count}条，更新{updated_count}条")
        
    except Exception as e:
        db.rollback()
        print(f"[{datetime.now()}] 保存GPR数据到数据库时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def fetch_and_save_gpr_data():
    """
    下载并保存GPR数据的主函数
    """
    data_list = fetch_and_parse_gpr_data()
    
    if data_list:
        save_gpr_data_to_db(data_list)
        return True
    else:
        print(f"[{datetime.now()}] 未获取到GPR数据")
        return False
