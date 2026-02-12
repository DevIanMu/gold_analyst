from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.gold_price import GoldPrice
from app.models.macro_data import MacroData


class FundamentalAnalysisDataFetcher:
    """基本面分析数据获取器"""
    
    @staticmethod
    def fetch_market_data(db: Session) -> Dict[str, Any]:
        """
        获取基本面分析所需的市场数据
        
        Returns:
            包含所有市场数据的字典
        """
        return {
            'dxy_1h': FundamentalAnalysisDataFetcher.fetch_dxy_1h(db),
            'dxy_1d': FundamentalAnalysisDataFetcher.fetch_dxy_1d(db),
            'fed_funds_rate': FundamentalAnalysisDataFetcher.fetch_fed_funds_rate(db),
            'cpi': FundamentalAnalysisDataFetcher.fetch_cpi(db),
            'nonfarm_payrolls': FundamentalAnalysisDataFetcher.fetch_nonfarm_payrolls(db),
            'dgs10': FundamentalAnalysisDataFetcher.fetch_dgs10(db),
            'dfii10': FundamentalAnalysisDataFetcher.fetch_dfii10(db),
            'gold_1h': FundamentalAnalysisDataFetcher.fetch_gold_1h(db),
            'gold_1d': FundamentalAnalysisDataFetcher.fetch_gold_1d(db),
        }
    
    @staticmethod
    def fetch_dxy_1h(db: Session, limit: int = 24) -> List[Dict[str, Any]]:
        """
        获取美元指数1小时数据（最新24个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认24
        
        Returns:
            美元指数1小时数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'dxy_1h'
        ).order_by(MacroData.timestamp.desc()).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                'value': d.value,
                'change': d.change,
                'change_percent': d.change_percent
            })
        
        return result
    
    @staticmethod
    def fetch_dxy_1d(db: Session, limit: int = 30) -> List[Dict[str, Any]]:
        """
        获取美元指数日线数据（最新30个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认30
        
        Returns:
            美元指数日线数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'dxy_1d'
        ).order_by(MacroData.timestamp.desc()).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                'value': d.value,
                'change': d.change,
                'change_percent': d.change_percent
            })
        
        return result
    
    @staticmethod
    def fetch_fed_funds_rate(db: Session, limit: int = 6) -> List[Dict[str, Any]]:
        """
        获取美联储利率数据（最新6次利率决议，每月月底数据点）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认6
        
        Returns:
            美联储利率数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'fed_funds_rate'
        ).order_by(MacroData.timestamp.desc()).all()
        
        result = []
        seen_months = set()
        
        for d in data:
            if d.timestamp:
                month_key = d.timestamp.strftime('%Y-%m')
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    result.append({
                        'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                        'value': d.value,
                        'change': d.change,
                        'change_percent': d.change_percent
                    })
                    if len(result) >= limit:
                        break
        
        return result
    
    @staticmethod
    def fetch_cpi(db: Session, limit: int = 6) -> List[Dict[str, Any]]:
        """
        获取美国CPI数据（最新6个月度数据点，覆盖6个月）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认6
        
        Returns:
            CPI数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'cpi'
        ).order_by(MacroData.timestamp.desc()).all()
        
        result = []
        seen_months = set()
        
        for d in data:
            if d.timestamp:
                month_key = d.timestamp.strftime('%Y-%m')
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    result.append({
                        'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                        'value': d.value,
                        'change': d.change,
                        'change_percent': d.change_percent
                    })
                    if len(result) >= limit:
                        break
        
        return result
    
    @staticmethod
    def fetch_nonfarm_payrolls(db: Session, limit: int = 6) -> List[Dict[str, Any]]:
        """
        获取美国非农就业数据（最新6个月度数据点）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认6
        
        Returns:
            非农就业数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'nonfarm_payrolls'
        ).order_by(MacroData.timestamp.desc()).all()
        
        result = []
        seen_months = set()
        
        for d in data:
            if d.timestamp:
                month_key = d.timestamp.strftime('%Y-%m')
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    result.append({
                        'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                        'value': d.value,
                        'change': d.change,
                        'change_percent': d.change_percent
                    })
                    if len(result) >= limit:
                        break
        
        return result
    
    @staticmethod
    def fetch_dgs10(db: Session, limit: int = 30) -> List[Dict[str, Any]]:
        """
        获取美国10年期国债利率数据（最新30个交易日）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认30
        
        Returns:
            10年期国债利率数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'dgs10'
        ).order_by(MacroData.timestamp.desc()).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                'value': d.value,
                'change': d.change,
                'change_percent': d.change_percent
            })
        
        return result
    
    @staticmethod
    def fetch_dfii10(db: Session, limit: int = 30) -> List[Dict[str, Any]]:
        """
        获取美国10年期TIPS利率数据（最新30个交易日）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认30
        
        Returns:
            10年期TIPS利率数据列表
        """
        data = db.query(MacroData).filter(
            MacroData.data_type == 'dfii10'
        ).order_by(MacroData.timestamp.desc()).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'timestamp': d.timestamp.isoformat() if d.timestamp else None,
                'value': d.value,
                'change': d.change,
                'change_percent': d.change_percent
            })
        
        return result
    
    @staticmethod
    def fetch_gold_1h(db: Session, limit: int = 24) -> List[Dict[str, Any]]:
        """
        获取黄金价格1小时数据（最新24个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认24
        
        Returns:
            黄金价格1小时数据列表
        """
        prices = db.query(GoldPrice).filter(
            GoldPrice.period == '1h'
        ).order_by(GoldPrice.timestamp.desc()).limit(limit).all()
        
        result = []
        for price in reversed(prices):
            result.append({
                'timestamp': price.timestamp.isoformat() if price.timestamp else None,
                'open': price.open,
                'high': price.high,
                'low': price.low,
                'close': price.close,
                'volume': price.volume
            })
        
        return result
    
    @staticmethod
    def fetch_gold_1d(db: Session, limit: int = 30) -> List[Dict[str, Any]]:
        """
        获取黄金价格日线数据（最新30个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认30
        
        Returns:
            黄金价格日线数据列表
        """
        prices = db.query(GoldPrice).filter(
            GoldPrice.period == '1d'
        ).order_by(GoldPrice.timestamp.desc()).limit(limit).all()
        
        result = []
        for price in reversed(prices):
            result.append({
                'timestamp': price.timestamp.isoformat() if price.timestamp else None,
                'open': price.open,
                'high': price.high,
                'low': price.low,
                'close': price.close,
                'volume': price.volume
            })
        
        return result
