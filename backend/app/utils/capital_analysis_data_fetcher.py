from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.gold_price import GoldPrice
from app.models.macro_data import MacroData
from app.models.gld_holdings import GLDHolding
from app.models.iau_holdings import IAUHolding
from app.models.cot_report import COTReport


class CapitalAnalysisDataFetcher:
    """资金面分析数据获取器"""
    
    @staticmethod
    def fetch_market_data(db: Session) -> Dict[str, Any]:
        """
        获取资金面分析所需的市场数据
        
        Returns:
            包含所有市场数据的字典
        """
        return {
            'dxy_1d': CapitalAnalysisDataFetcher.fetch_dxy_1d(db),
            'gold_1d': CapitalAnalysisDataFetcher.fetch_gold_1d(db),
            'gld_holdings': CapitalAnalysisDataFetcher.fetch_gld_holdings(db),
            'iau_holdings': CapitalAnalysisDataFetcher.fetch_iau_holdings(db),
            'cot_reports': CapitalAnalysisDataFetcher.fetch_cot_reports(db),
        }
    
    @staticmethod
    def fetch_dxy_1d(db: Session, limit: int = 60) -> List[Dict[str, Any]]:
        """
        获取美元指数日线数据（最新60个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认60
        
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
    def fetch_gold_1d(db: Session, limit: int = 60) -> List[Dict[str, Any]]:
        """
        获取黄金价格日线数据（最新60个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认60
        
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
    
    @staticmethod
    def fetch_gld_holdings(db: Session, limit: int = 60) -> List[Dict[str, Any]]:
        """
        获取GLD ETF持仓数据（最新60个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认60
        
        Returns:
            GLD持仓数据列表
        """
        data = db.query(GLDHolding).order_by(
            GLDHolding.date.desc()
        ).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'date': d.date.isoformat() if d.date else None,
                'gld_close': d.gld_close,
                'nav_per_gld_in_gold': d.nav_per_gld_in_gold,
                'nav_share_1030am': d.nav_share_1030am,
                'indicative_price_415pm': d.indicative_price_415pm,
                'bid_ask_midpoint_415pm': d.bid_ask_midpoint_415pm,
                'premium_discount': d.premium_discount,
                'daily_share_volume': d.daily_share_volume,
                'total_nav_ounces': d.total_nav_ounces,
                'total_nav_tonnes': d.total_nav_tonnes,
                'total_nav_value': d.total_nav_value
            })
        
        return result
    
    @staticmethod
    def fetch_iau_holdings(db: Session, limit: int = 60) -> List[Dict[str, Any]]:
        """
        获取IAU ETF持仓数据（最新60个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认60
        
        Returns:
            IAU持仓数据列表
        """
        data = db.query(IAUHolding).order_by(
            IAUHolding.date.desc()
        ).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'date': d.date.isoformat() if d.date else None,
                'nav_per_share': d.nav_per_share,
                'ex_dividends': d.ex_dividends,
                'shares_outstanding': d.shares_outstanding,
                'total_nav': d.total_nav
            })
        
        return result
    
    @staticmethod
    def fetch_cot_reports(db: Session, limit: int = 24) -> List[Dict[str, Any]]:
        """
        获取COT报告数据（最新20-24个）
        
        Args:
            db: 数据库会话
            limit: 获取数量，默认24
        
        Returns:
            COT报告数据列表
        """
        data = db.query(COTReport).order_by(
            COTReport.report_date.desc()
        ).limit(limit).all()
        
        result = []
        for d in reversed(data):
            result.append({
                'report_date': d.report_date.isoformat() if d.report_date else None,
                'producer_merchant_open_interest': d.producer_merchant_open_interest,
                'producer_merchant_long': d.producer_merchant_long,
                'producer_merchant_short': d.producer_merchant_short,
                'swap_dealers_open_interest': d.swap_dealers_open_interest,
                'swap_dealers_long': d.swap_dealers_long,
                'swap_dealers_short': d.swap_dealers_short,
                'managed_money_open_interest': d.managed_money_open_interest,
                'managed_money_long': d.managed_money_long,
                'managed_money_short': d.managed_money_short,
                'other_reportables_open_interest': d.other_reportables_open_interest,
                'other_reportables_long': d.other_reportables_long,
                'other_reportables_short': d.other_reportables_short,
                'nonreportable_open_interest': d.nonreportable_open_interest,
                'nonreportable_long': d.nonreportable_long,
                'nonreportable_short': d.nonreportable_short,
                'commercial_long': d.commercial_long,
                'commercial_short': d.commercial_short,
                'commercial_net': d.commercial_net,
                'all_long': d.all_long,
                'all_short': d.all_short,
                'all_open_interest': d.all_open_interest
            })
        
        return result
    
    @staticmethod
    def validate_market_data(market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证市场数据的完整性和合理性
        
        Args:
            market_data: 市场数据
        
        Returns:
            验证结果字典
        """
        validation_result = {
            'valid': True,
            'issues': [],
            'warnings': []
        }
        
        required_keys = [
            'dxy_1d',
            'gold_1d',
            'gld_holdings',
            'iau_holdings',
            'cot_reports'
        ]
        
        for key in required_keys:
            if key not in market_data:
                validation_result['valid'] = False
                validation_result['issues'].append(f'缺少必要数据: {key}')
            elif not market_data[key]:
                validation_result['warnings'].append(f'数据为空: {key}')
        
        if len(market_data.get('dxy_1d', [])) < 30:
            validation_result['warnings'].append('美元指数日线数据不足30个，可能影响分析准确性')
        
        if len(market_data.get('gold_1d', [])) < 30:
            validation_result['warnings'].append('黄金价格日线数据不足30个，可能影响分析准确性')
        
        if len(market_data.get('gld_holdings', [])) < 30:
            validation_result['warnings'].append('GLD持仓数据不足30个，可能影响分析准确性')
        
        if len(market_data.get('iau_holdings', [])) < 30:
            validation_result['warnings'].append('IAU持仓数据不足30个，可能影响分析准确性')
        
        if len(market_data.get('cot_reports', [])) < 10:
            validation_result['warnings'].append('COT报告数据不足10个，可能影响分析准确性')
        
        return validation_result
