from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.ai_reports import AIReport
from app.utils.doubao_client import DoubaoClient
from app.utils.news_analysis_data_fetcher import NewsAnalysisDataFetcher


class NewsAnalysisAgent:
    """消息面分析Agent"""
    
    def __init__(self, db: Session):
        """
        初始化消息面分析Agent
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.doubao_client = DoubaoClient()
        self.data_fetcher = NewsAnalysisDataFetcher()
    
    def _build_news_list_text(self, news_list: list, language: str = 'zh') -> str:
        """
        构建资讯列表文本
        
        Args:
            news_list: 资讯列表
            language: 语言（zh/en）
        
        Returns:
            格式化的资讯列表文本
        """
        if not news_list:
            return "无相关资讯数据" if language == 'zh' else "No relevant news data"
        
        result = []
        for i, news in enumerate(news_list[:50], 1):
            publish_time_str = news['publish_time'].strftime('%Y-%m-%d %H:%M') if news['publish_time'] else 'N/A'
            if language == 'zh':
                result.append(f"{i}. [{publish_time_str}] {news['title']}\n   分析: {news['summary']}")
            else:
                result.append(f"{i}. [{publish_time_str}] {news['title']}\n   Analysis: {news['summary']}")
        
        return '\n'.join(result)
    
    def _build_chinese_prompt(self, news_list: list, gpr_data: Dict[str, Any]) -> str:
        """
        构建中文提示词
        
        Args:
            news_list: 资讯列表
            gpr_data: GPR数据
        
        Returns:
            中文提示词
        """
        total_num = len(news_list)
        list_of_50_results = self._build_news_list_text(news_list, 'zh')
        latest_gpr = gpr_data.get('latest_gpr', 'N/A')
        months_num = gpr_data.get('months_num', 3)
        trend_gpr = gpr_data.get('trend_gpr', 'N/A')
        
        prompt = f"""【输入数据】
1. 近24h黄金资讯单篇分析（共{total_num}条，来源：资讯数据表summary字段）：
{list_of_50_results}
2. 全球地缘风险指数GPR：最新月度数据{latest_gpr}，近{months_num}月趋势{trend_gpr}

【规则】
1. 仅保留交易参考信息，每部分≤100字，无多余内容
2. 核心驱动因素仅填1个，优先：美联储、特朗普、沃什、通胀、加息、GPR地缘风险、避险
3. 明确24h内影响方向
4. 必用术语：看多/看空/中性，利好/利空/中性

【输出格式】
【中文报告】
1. 整体情绪：
2. 核心驱动因素：
3. 消息面对金价影响："""
        
        return prompt
    
    def _build_english_prompt(self, news_list: list, gpr_data: Dict[str, Any]) -> str:
        """
        构建英文提示词
        
        Args:
            news_list: 资讯列表
            gpr_data: GPR数据
        
        Returns:
            英文提示词
        """
        total_num = len(news_list)
        list_of_50_results = self._build_news_list_text(news_list, 'en')
        latest_gpr = gpr_data.get('latest_gpr', 'N/A')
        months_num = gpr_data.get('months_num', 3)
        trend_gpr = gpr_data.get('trend_gpr', 'N/A')
        
        prompt = f"""【Input Data】
1. Gold news analysis past 24h (total {total_num}, source: summary field):
{list_of_50_results}
2. Geopolitical Risk Index (GPR): latest monthly {latest_gpr}, past {months_num} months trend {trend_gpr}

【Rules】
1. Only trading reference, max 100 words per part, no extra content
2. Only 1 core factor, prioritize: Fed, Trump, Kevin Warsh, inflation, rate hike, GPR, safe-haven demand
3. Clear impact within 24h
4. Mandatory terms: bullish/bearish/neutral; bullish factor/bearish factor

【Output Format】
【English Report】
1. Overall sentiment:
2. Core driving factors:
3. Impact on gold price:"""
        
        return prompt
    
    def generate_and_save_report(self) -> Dict[str, Any]:
        """
        生成并保存消息面分析报告（中英文版本）
        
        Returns:
            包含生成结果的字典
        """
        try:
            all_data = self.data_fetcher.fetch_all_data(hours=24, gpr_months=3)
            news_list = all_data['news_list']
            gpr_data = all_data['gpr_data']
            
            if not news_list:
                return {
                    'success': False,
                    'message': '没有可用的资讯数据',
                    'error': 'No news data available'
                }
            
            zh_prompt = self._build_chinese_prompt(news_list, gpr_data)
            en_prompt = self._build_english_prompt(news_list, gpr_data)
            
            zh_report = self.doubao_client.generate_response(zh_prompt, language='zh')
            en_report = self.doubao_client.generate_response(en_prompt, language='en')
            
            report_time = datetime.now()
            
            zh_ai_report = AIReport(
                report_type='news',
                language='zh',
                content=zh_report,
                timestamp=report_time
            )
            self.db.add(zh_ai_report)
            
            en_ai_report = AIReport(
                report_type='news',
                language='en',
                content=en_report,
                timestamp=report_time
            )
            self.db.add(en_ai_report)
            
            self.db.commit()
            
            return {
                'success': True,
                'message': '消息面分析报告生成成功',
                'timestamp': report_time.isoformat(),
                'zh_report_id': zh_ai_report.id,
                'en_report_id': en_ai_report.id,
                'news_count': len(news_list),
                'gpr_latest': gpr_data.get('latest_gpr')
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                'success': False,
                'message': f'消息面分析报告生成失败: {str(e)}',
                'error': str(e)
            }
    
    def generate_report(self) -> Dict[str, Any]:
        """
        生成消息面分析报告（不保存到数据库）
        
        Returns:
            包含生成结果的字典
        """
        try:
            all_data = self.data_fetcher.fetch_all_data(hours=24, gpr_months=3)
            news_list = all_data['news_list']
            gpr_data = all_data['gpr_data']
            
            if not news_list:
                return {
                    'success': False,
                    'message': '没有可用的资讯数据',
                    'error': 'No news data available'
                }
            
            zh_prompt = self._build_chinese_prompt(news_list, gpr_data)
            en_prompt = self._build_english_prompt(news_list, gpr_data)
            
            zh_report = self.doubao_client.generate_response(zh_prompt, language='zh')
            en_report = self.doubao_client.generate_response(en_prompt, language='en')
            
            return {
                'success': True,
                'message': '消息面分析报告生成成功',
                'timestamp': datetime.now().isoformat(),
                'zh_report': zh_report,
                'en_report': en_report,
                'news_count': len(news_list),
                'gpr_latest': gpr_data.get('latest_gpr')
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'消息面分析报告生成失败: {str(e)}',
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
                report_type='news',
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
        获取最新的消息面分析报告
        
        Args:
            language: 语言（zh/en）
        
        Returns:
            最新的AIReport对象，没有则返回None
        """
        try:
            report = self.db.query(AIReport).filter(
                AIReport.report_type == 'news',
                AIReport.language == language
            ).order_by(AIReport.timestamp.desc()).first()
            
            return report
            
        except Exception as e:
            print(f"获取报告失败: {str(e)}")
            return None
    
    def get_latest_reports(self) -> Dict[str, Optional[AIReport]]:
        """
        获取最新的中英文消息面分析报告
        
        Returns:
            包含中英文报告的字典
        """
        return {
            'zh': self.get_latest_report('zh'),
            'en': self.get_latest_report('en')
        }
