from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.ai_reports import AIReport
from app.utils.doubao_client import DoubaoClient
from app.utils.review_data_fetcher import ReviewDataFetcher


class ReviewAgent:
    """24h行情回顾Agent"""
    
    def __init__(self, db: Session):
        """
        初始化24h行情回顾Agent
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.doubao_client = DoubaoClient()
        self.data_fetcher = ReviewDataFetcher()
    
    def _build_price_data_text(self, price_list: list) -> str:
        """
        构建价格数据文本
        
        Args:
            price_list: 价格列表
        
        Returns:
            格式化的价格数据文本
        """
        if not price_list:
            return "无价格数据"
        
        result = []
        for i, price in enumerate(price_list, 1):
            timestamp_str = price['timestamp'].strftime('%Y-%m-%d %H:%M') if price['timestamp'] else 'N/A'
            result.append(f"{i}. [{timestamp_str}] 开:{price['open']} 高:{price['high']} 低:{price['low']} 收:{price['close']}")
        
        return '\n'.join(result)
    
    def _build_chinese_prompt(self, price_data_1h: list, news_summary_cn: str) -> str:
        """
        构建中文提示词
        
        Args:
            price_data_1h: 1h价格数据
            news_summary_cn: 中文消息面报告
        
        Returns:
            中文提示词
        """
        price_data_text = self._build_price_data_text(price_data_1h)
        
        prompt = f"""你是专业黄金短线行情分析师。
请根据以下两项数据，完成**近24小时黄金行情回顾**：

【数据1】近24小时黄金1小时线价格数据：
{price_data_text}

【数据2】近24小时黄金消息面分析报告（中文版）：
{news_summary_cn}

规则：
1. 仅复盘过去24小时行情，**不预测未来**。
2. 必须同时结合：**价格走势（区间、高低点、节奏）** + **消息面驱动**。
3. 核心驱动优先识别：美联储、特朗普、沃什、通胀、加息、避险、美元指数。
4. 语言专业简洁，总字数不超过150字。
5. 按固定结构输出纯文本：

走势：
关键价格：
核心驱动："""
        
        return prompt
    
    def _build_english_prompt(self, price_data_1h: list, news_summary_en: str) -> str:
        """
        构建英文提示词
        
        Args:
            price_data_1h: 1h价格数据
            news_summary_en: 英文消息面报告
        
        Returns:
            英文提示词
        """
        price_data_text = self._build_price_data_text(price_data_1h)
        
        prompt = f"""You are a professional gold short-term market analyst.
Please provide a **24-hour gold market review** based on two data below:

[Data 1] Gold 1-hour price data in the past 24h:
{price_data_text}

[Data 2] 24h gold news summary report (English version):
{news_summary_en}

Rules:
1. Review only the past 24 hours, **no future prediction**.
2. Combine both: **price action (range, high/low, rhythm)** + **news drivers**.
3. Priority drivers: Fed, Trump, Kevin Warsh, inflation, rate hike, safe-haven, DXY.
4. Professional & concise, total ≤150 words.
5. Output in fixed structure:

Price action:
Key levels:
Key drivers:"""
        
        return prompt
    
    def generate_and_save_report(self) -> Dict[str, Any]:
        """
        生成并保存24h行情回顾报告（中英文版本）
        
        Returns:
            包含生成结果的字典
        """
        try:
            all_data = self.data_fetcher.fetch_all_data(hours=24)
            price_data_1h = all_data['price_data_1h']
            news_summary_cn = all_data['news_summary_cn'] or '暂无消息面分析报告'
            news_summary_en = all_data['news_summary_en'] or 'No news analysis report available'
            
            if not price_data_1h:
                return {
                    'success': False,
                    'message': '没有可用的价格数据',
                    'error': 'No price data available'
                }
            
            zh_prompt = self._build_chinese_prompt(price_data_1h, news_summary_cn)
            en_prompt = self._build_english_prompt(price_data_1h, news_summary_en)
            
            zh_report = self.doubao_client.generate_response(zh_prompt, language='zh')
            en_report = self.doubao_client.generate_response(en_prompt, language='en')
            
            report_time = datetime.now()
            
            zh_ai_report = AIReport(
                report_type='review',
                language='zh',
                content=zh_report,
                timestamp=report_time
            )
            self.db.add(zh_ai_report)
            
            en_ai_report = AIReport(
                report_type='review',
                language='en',
                content=en_report,
                timestamp=report_time
            )
            self.db.add(en_ai_report)
            
            self.db.commit()
            
            return {
                'success': True,
                'message': '24h行情回顾报告生成成功',
                'timestamp': report_time.isoformat(),
                'zh_report_id': zh_ai_report.id,
                'en_report_id': en_ai_report.id,
                'price_count': len(price_data_1h)
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                'success': False,
                'message': f'24h行情回顾报告生成失败: {str(e)}',
                'error': str(e)
            }
    
    def generate_report(self) -> Dict[str, Any]:
        """
        生成24h行情回顾报告（不保存到数据库）
        
        Returns:
            包含生成结果的字典
        """
        try:
            all_data = self.data_fetcher.fetch_all_data(hours=24)
            price_data_1h = all_data['price_data_1h']
            news_summary_cn = all_data['news_summary_cn'] or '暂无消息面分析报告'
            news_summary_en = all_data['news_summary_en'] or 'No news analysis report available'
            
            if not price_data_1h:
                return {
                    'success': False,
                    'message': '没有可用的价格数据',
                    'error': 'No price data available'
                }
            
            zh_prompt = self._build_chinese_prompt(price_data_1h, news_summary_cn)
            en_prompt = self._build_english_prompt(price_data_1h, news_summary_en)
            
            zh_report = self.doubao_client.generate_response(zh_prompt, language='zh')
            en_report = self.doubao_client.generate_response(en_prompt, language='en')
            
            return {
                'success': True,
                'message': '24h行情回顾报告生成成功',
                'timestamp': datetime.now().isoformat(),
                'zh_report': zh_report,
                'en_report': en_report,
                'price_count': len(price_data_1h)
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'24h行情回顾报告生成失败: {str(e)}',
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
                report_type='review',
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
        获取最新的24h行情回顾报告
        
        Args:
            language: 语言（zh/en）
        
        Returns:
            最新的AIReport对象，没有则返回None
        """
        try:
            report = self.db.query(AIReport).filter(
                AIReport.report_type == 'review',
                AIReport.language == language
            ).order_by(AIReport.timestamp.desc()).first()
            
            return report
            
        except Exception as e:
            print(f"获取报告失败: {str(e)}")
            return None
    
    def get_latest_reports(self) -> Dict[str, Optional[AIReport]]:
        """
        获取最新的中英文24h行情回顾报告
        
        Returns:
            包含中英文报告的字典
        """
        return {
            'zh': self.get_latest_report('zh'),
            'en': self.get_latest_report('en')
        }
