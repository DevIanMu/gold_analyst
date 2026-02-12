from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, Column, String, Text, DateTime, desc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.gold_price import GoldPrice
from app.models.ai_reports import AIReport

Base = declarative_base()


class ReviewDataFetcher:
    """24h行情回顾数据获取器"""
    
    def __init__(self):
        self.engine = create_engine(f"sqlite:///{settings.SQLITE_DB}")
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def fetch_1h_prices(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        获取最近N小时的1h价格数据
        
        Args:
            hours: 小时数，默认24小时
        
        Returns:
            价格数据列表
        """
        db = self.SessionLocal()
        
        try:
            prices = db.query(GoldPrice).filter(
                GoldPrice.period == '1h'
            ).order_by(desc(GoldPrice.timestamp)).limit(hours).all()
            
            result = []
            for price in reversed(prices):
                result.append({
                    'timestamp': price.timestamp,
                    'open': price.open,
                    'high': price.high,
                    'low': price.low,
                    'close': price.close,
                    'volume': price.volume
                })
            
            return result
            
        except Exception as e:
            print(f"获取1h价格数据失败: {str(e)}")
            return []
        finally:
            db.close()
    
    def fetch_latest_news_summary(self, language: str = 'zh') -> Optional[str]:
        """
        获取最新的消息面分析报告
        
        Args:
            language: 语言（zh/en）
        
        Returns:
            报告内容，没有则返回None
        """
        db = self.SessionLocal()
        
        try:
            report = db.query(AIReport).filter(
                AIReport.report_type == 'news',
                AIReport.language == language
            ).order_by(desc(AIReport.timestamp)).first()
            
            if report:
                return report.content
            return None
            
        except Exception as e:
            print(f"获取消息面报告失败: {str(e)}")
            return None
        finally:
            db.close()
    
    def fetch_all_data(self, hours: int = 24) -> Dict[str, Any]:
        """
        获取24h行情回顾所需的所有数据
        
        Args:
            hours: 小时数，默认24小时
        
        Returns:
            包含所有数据的字典
        """
        price_data_1h = self.fetch_1h_prices(hours)
        news_summary_cn = self.fetch_latest_news_summary('zh')
        news_summary_en = self.fetch_latest_news_summary('en')
        
        return {
            'price_data_1h': price_data_1h,
            'news_summary_cn': news_summary_cn,
            'news_summary_en': news_summary_en
        }
