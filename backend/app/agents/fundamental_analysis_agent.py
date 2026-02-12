from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.ai_reports import AIReport
from app.utils.doubao_client import DoubaoClient
from app.utils.fundamental_analysis_data_fetcher import FundamentalAnalysisDataFetcher


class FundamentalAnalysisAgent:
    """基本面分析Agent"""
    
    def __init__(self, db: Session):
        """
        初始化基本面分析Agent
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.doubao_client = DoubaoClient()
        self.data_fetcher = FundamentalAnalysisDataFetcher()
    
    def generate_and_save_report(self) -> Dict[str, Any]:
        """
        生成并保存基本面分析报告（中英文版本）
        
        Returns:
            包含生成结果的字典
        """
        try:
            market_data = self.data_fetcher.fetch_market_data(self.db)
            
            zh_report = self.doubao_client.generate_fundamental_analysis(market_data, language='zh')
            en_report = self.doubao_client.generate_fundamental_analysis(market_data, language='en')
            
            report_time = datetime.now()
            
            zh_ai_report = AIReport(
                report_type='fundamental',
                language='zh',
                content=zh_report,
                timestamp=report_time
            )
            self.db.add(zh_ai_report)
            
            en_ai_report = AIReport(
                report_type='fundamental',
                language='en',
                content=en_report,
                timestamp=report_time
            )
            self.db.add(en_ai_report)
            
            self.db.commit()
            
            return {
                'success': True,
                'message': '基本面分析报告生成成功',
                'timestamp': report_time.isoformat(),
                'zh_report_id': zh_ai_report.id,
                'en_report_id': en_ai_report.id
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                'success': False,
                'message': f'基本面分析报告生成失败: {str(e)}',
                'error': str(e)
            }
    
    def generate_report(self) -> Dict[str, Any]:
        """
        生成基本面分析报告（不保存到数据库）
        
        Returns:
            包含生成结果的字典
        """
        try:
            market_data = self.data_fetcher.fetch_market_data(self.db)
            
            zh_report = self.doubao_client.generate_fundamental_analysis(market_data, language='zh')
            en_report = self.doubao_client.generate_fundamental_analysis(market_data, language='en')
            
            return {
                'success': True,
                'message': '基本面分析报告生成成功',
                'timestamp': datetime.now().isoformat(),
                'zh_report': zh_report,
                'en_report': en_report
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'基本面分析报告生成失败: {str(e)}',
                'error': str(e)
            }
    
    def save_report(self, content: str, language: str = 'zh', 
                   report_time: Optional[datetime] = None) -> Optional[AIReport]:
        """
        保存分析报告到数据库
        
        Args:
            content: 报告内容
            language: 语言（zh/en）
            report_time: 报告时间，默认为当前时间
        
        Returns:
            保存的AIReport对象，失败返回None
        """
        try:
            if report_time is None:
                report_time = datetime.now()
            
            ai_report = AIReport(
                report_type='fundamental',
                language=language,
                content=content,
                timestamp=report_time
            )
            
            self.db.add(ai_report)
            self.db.commit()
            self.db.refresh(ai_report)
            
            return ai_report
            
        except Exception as e:
            self.db.rollback()
            print(f"保存报告失败: {str(e)}")
            return None
    
    def get_latest_report(self, language: str = 'zh') -> Optional[AIReport]:
        """
        获取最新的基本面分析报告
        
        Args:
            language: 语言（zh/en）
        
        Returns:
            最新的AIReport对象，没有则返回None
        """
        try:
            report = self.db.query(AIReport).filter(
                AIReport.report_type == 'fundamental',
                AIReport.language == language
            ).order_by(AIReport.timestamp.desc()).first()
            
            return report
            
        except Exception as e:
            print(f"获取报告失败: {str(e)}")
            return None
    
    def get_latest_reports(self) -> Dict[str, Optional[AIReport]]:
        """
        获取最新的中英文基本面分析报告
        
        Returns:
            包含中英文报告的字典
        """
        return {
            'zh': self.get_latest_report('zh'),
            'en': self.get_latest_report('en')
        }
    
    def validate_market_data(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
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
            'dxy_1h', 'dxy_1d',
            'fed_funds_rate',
            'cpi',
            'nonfarm_payrolls',
            'dgs10',
            'dfii10',
            'gold_1h', 'gold_1d'
        ]
        
        for key in required_keys:
            if key not in market_data:
                validation_result['valid'] = False
                validation_result['issues'].append(f'缺少必要数据: {key}')
            elif not market_data[key]:
                validation_result['warnings'].append(f'数据为空: {key}')
        
        if len(market_data.get('dxy_1h', [])) < 10:
            validation_result['warnings'].append('美元指数1H数据不足10个，可能影响分析准确性')
        
        if len(market_data.get('dxy_1d', [])) < 10:
            validation_result['warnings'].append('美元指数日线数据不足10个，可能影响分析准确性')
        
        if len(market_data.get('gold_1h', [])) < 10:
            validation_result['warnings'].append('黄金价格1H数据不足10个，可能影响分析准确性')
        
        if len(market_data.get('gold_1d', [])) < 10:
            validation_result['warnings'].append('黄金价格日线数据不足10个，可能影响分析准确性')
        
        if len(market_data.get('fed_funds_rate', [])) < 3:
            validation_result['warnings'].append('美联储利率数据不足3个，可能影响分析准确性')
        
        if len(market_data.get('cpi', [])) < 3:
            validation_result['warnings'].append('CPI数据不足3个，可能影响分析准确性')
        
        if len(market_data.get('nonfarm_payrolls', [])) < 3:
            validation_result['warnings'].append('非农就业数据不足3个，可能影响分析准确性')
        
        return validation_result
