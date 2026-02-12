from typing import Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.agents.fundamental_analysis_agent import FundamentalAnalysisAgent
from app.database import get_db


def run_fundamental_analysis_task() -> Dict[str, Any]:
    """
    执行基本面分析任务
    
    Returns:
        任务执行结果
    """
    db = next(get_db())
    
    try:
        agent = FundamentalAnalysisAgent(db)
        result = agent.generate_and_save_report()
        
        print(f"[{datetime.now()}] 基本面分析任务执行完成: {result['message']}")
        
        return result
        
    except Exception as e:
        error_msg = f"基本面分析任务执行失败: {str(e)}"
        print(f"[{datetime.now()}] {error_msg}")
        
        return {
            'success': False,
            'message': error_msg,
            'error': str(e)
        }
        
    finally:
        db.close()


def generate_fundamental_report_only() -> Dict[str, Any]:
    """
    仅生成基本面分析报告（不保存到数据库）
    
    Returns:
        任务执行结果
    """
    db = next(get_db())
    
    try:
        agent = FundamentalAnalysisAgent(db)
        result = agent.generate_report()
        
        print(f"[{datetime.now()}] 基本面分析报告生成完成: {result['message']}")
        
        return result
        
    except Exception as e:
        error_msg = f"基本面分析报告生成失败: {str(e)}"
        print(f"[{datetime.now()}] {error_msg}")
        
        return {
            'success': False,
            'message': error_msg,
            'error': str(e)
        }
        
    finally:
        db.close()
