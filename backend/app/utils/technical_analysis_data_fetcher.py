from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
from sqlalchemy.orm import Session
from app.models.gold_price import GoldPrice
from app.models.technical_indicators import TechnicalIndicator


class TechnicalAnalysisDataFetcher:
    """技术分析数据获取器"""
    
    @staticmethod
    def fetch_market_data(db: Session) -> Dict[str, Any]:
        """
        获取技术分析所需的市场数据
        
        Returns:
            包含所有市场数据的字典
        """
        return {
            '1h_prices': TechnicalAnalysisDataFetcher.fetch_1h_prices(db),
            '1d_prices': TechnicalAnalysisDataFetcher.fetch_1d_prices(db),
            '1h_ma5': TechnicalAnalysisDataFetcher.fetch_1h_ma5(db),
            '1d_ma5': TechnicalAnalysisDataFetcher.fetch_1d_ma5(db),
            '1h_ma10': TechnicalAnalysisDataFetcher.fetch_1h_ma10(db),
            '1d_ma10': TechnicalAnalysisDataFetcher.fetch_1d_ma10(db),
            '1h_ma60': TechnicalAnalysisDataFetcher.fetch_1h_ma60(db),
            '1d_ma60': TechnicalAnalysisDataFetcher.fetch_1d_ma60(db),
            '1h_macd': TechnicalAnalysisDataFetcher.fetch_1h_macd(db),
            '1d_macd': TechnicalAnalysisDataFetcher.fetch_1d_macd(db),
            '1h_rsi': TechnicalAnalysisDataFetcher.fetch_1h_rsi(db),
            '1d_rsi': TechnicalAnalysisDataFetcher.fetch_1d_rsi(db),
            '1h_kdj': TechnicalAnalysisDataFetcher.fetch_1h_kdj(db),
            '1d_kdj': TechnicalAnalysisDataFetcher.fetch_1d_kdj(db),
        }
    
    @staticmethod
    def fetch_1h_prices(db: Session, limit: int = 24) -> List[Dict[str, Any]]:
        """
        获取1小时价格数据（最新24个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认24
        
        Returns:
            价格数据列表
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
    def fetch_1d_prices(db: Session, limit: int = 15) -> List[Dict[str, Any]]:
        """
        获取1天价格数据（最新15个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认15
        
        Returns:
            价格数据列表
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
    
    @staticmethod
    def fetch_1h_ma5(db: Session, limit: int = 8) -> List[Dict[str, Any]]:
        """
        获取1小时MA5数据（最新8个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认8
        
        Returns:
            MA5数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA5',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_ma5(db: Session, limit: int = 8) -> List[Dict[str, Any]]:
        """
        获取1天MA5数据（最新8个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认8
        
        Returns:
            MA5数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA5',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1h_ma10(db: Session, limit: int = 12) -> List[Dict[str, Any]]:
        """
        获取1小时MA10数据（最新12个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认12
        
        Returns:
            MA10数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA10',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_ma10(db: Session, limit: int = 12) -> List[Dict[str, Any]]:
        """
        获取1天MA10数据（最新12个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认12
        
        Returns:
            MA10数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA10',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1h_ma60(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1小时MA60数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            MA60数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA60',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_ma60(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1天MA60数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            MA60数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MA60',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'ma': value.get('ma')
            })
        
        return result
    
    @staticmethod
    def fetch_1h_macd(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1小时MACD数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            MACD数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MACD',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'diff': value.get('diff'),
                'dea': value.get('dea'),
                'macd': value.get('macd')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_macd(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1天MACD数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            MACD数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'MACD',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'diff': value.get('diff'),
                'dea': value.get('dea'),
                'macd': value.get('macd')
            })
        
        return result
    
    @staticmethod
    def fetch_1h_rsi(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1小时RSI数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            RSI数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'RSI',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'rsi': value.get('rsi')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_rsi(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1天RSI数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            RSI数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'RSI',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'rsi': value.get('rsi')
            })
        
        return result
    
    @staticmethod
    def fetch_1h_kdj(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1小时KDJ数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            KDJ数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'KDJ',
            TechnicalIndicator.period == '1h'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'k': value.get('k'),
                'd': value.get('d'),
                'j': value.get('j')
            })
        
        return result
    
    @staticmethod
    def fetch_1d_kdj(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取1天KDJ数据（最新10个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认10
        
        Returns:
            KDJ数据列表
        """
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.indicator_type == 'KDJ',
            TechnicalIndicator.period == '1d'
        ).order_by(TechnicalIndicator.timestamp.desc()).limit(limit).all()
        
        result = []
        for ind in reversed(indicators):
            if isinstance(ind.value, str):
                value = json.loads(ind.value)
            else:
                value = ind.value if isinstance(ind.value, dict) else {}
            result.append({
                'k': value.get('k'),
                'd': value.get('d'),
                'j': value.get('j')
            })
        
        return result
