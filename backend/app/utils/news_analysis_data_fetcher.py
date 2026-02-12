from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, Column, String, Text, DateTime, desc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.gpr_data import GPRData

Base = declarative_base()


class News(Base):
    __tablename__ = "news"
    
    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    content = Column(Text)
    compressed_content = Column(Text)
    compressed_content_cn = Column(Text)
    summary = Column(Text)
    source = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False)
    publish_time = Column(DateTime)
    language = Column(String)
    created_at = Column(DateTime, default=datetime.now)


class NewsAnalysisDataFetcher:
    """消息面分析数据获取器"""
    
    def __init__(self):
        self.engine = create_engine(f"sqlite:///{settings.SQLITE_DB}")
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def fetch_recent_news(self, hours: int = 24) -> list:
        """
        获取最近N小时的资讯数据
        
        Args:
            hours: 小时数，默认24小时
        
        Returns:
            资讯列表，包含id, title, publish_time, summary
        """
        db = self.SessionLocal()
        
        try:
            time_threshold = datetime.now() - timedelta(hours=hours)
            
            news_list = db.query(News).filter(
                News.publish_time >= time_threshold,
                News.summary.isnot(None),
                News.summary != ''
            ).order_by(desc(News.publish_time)).all()
            
            result = []
            for news in news_list:
                result.append({
                    'id': news.id,
                    'title': news.title,
                    'publish_time': news.publish_time,
                    'summary': news.summary
                })
            
            return result
            
        except Exception as e:
            print(f"获取资讯数据失败: {str(e)}")
            return []
        finally:
            db.close()
    
    def fetch_recent_gpr_data(self, months: int = 3) -> Dict[str, Any]:
        """
        获取最近N个月的GPR数据
        
        Args:
            months: 月数，默认3个月
        
        Returns:
            GPR数据字典，包含latest_gpr, trend_gpr, months_num
        """
        db = self.SessionLocal()
        
        try:
            start_date = datetime.now() - timedelta(days=months * 30)
            
            gpr_data = db.query(GPRData).filter(
                GPRData.month >= start_date
            ).order_by(GPRData.month.asc()).all()
            
            if not gpr_data:
                return {
                    'latest_gpr': None,
                    'trend_gpr': 'insufficient data',
                    'months_num': months
                }
            
            first = gpr_data[0]
            last = gpr_data[-1]
            
            latest_gpr = last.gpr
            
            if first.gpr and last.gpr:
                gpr_change = last.gpr - first.gpr
                if gpr_change > 0.01:
                    trend_gpr = '上升'
                elif gpr_change < -0.01:
                    trend_gpr = '下降'
                else:
                    trend_gpr = '平稳'
            else:
                trend_gpr = 'insufficient data'
            
            return {
                'latest_gpr': latest_gpr,
                'trend_gpr': trend_gpr,
                'months_num': months
            }
            
        except Exception as e:
            print(f"获取GPR数据失败: {str(e)}")
            return {
                'latest_gpr': None,
                'trend_gpr': 'error',
                'months_num': months
            }
        finally:
            db.close()
    
    def fetch_all_data(self, hours: int = 24, gpr_months: int = 3) -> Dict[str, Any]:
        """
        获取消息面分析所需的所有数据
        
        Args:
            hours: 资讯小时数，默认24小时
            gpr_months: GPR月数，默认3个月
        
        Returns:
            包含所有数据的字典
        """
        news_list = self.fetch_recent_news(hours)
        gpr_data = self.fetch_recent_gpr_data(gpr_months)
        
        return {
            'news_list': news_list,
            'gpr_data': gpr_data
        }
