from typing import Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import get_db
from app.agents.review_agent import ReviewAgent


def run_review_task() -> Dict[str, Any]:
    """
    执行24h行情回顾任务
    
    Returns:
        任务执行结果
    """
    db = next(get_db())
    
    try:
        agent = ReviewAgent(db)
        result = agent.generate_and_save_report()
        
        print(f"[{datetime.now()}] 24h行情回顾任务执行完成: {result['message']}")
        
        return result
        
    except Exception as e:
        error_msg = f"24h行情回顾任务执行失败: {str(e)}"
        print(f"[{datetime.now()}] {error_msg}")
        
        return {
            'success': False,
            'message': error_msg,
            'error': str(e)
        }
        
    finally:
        db.close()


def generate_review_report_only() -> Dict[str, Any]:
    """
    仅生成24h行情回顾报告（不保存到数据库）
    
    Returns:
        任务执行结果
    """
    db = next(get_db())
    
    try:
        agent = ReviewAgent(db)
        result = agent.generate_report()
        
        print(f"[{datetime.now()}] 24h行情回顾报告生成完成: {result['message']}")
        
        return result
        
    except Exception as e:
        error_msg = f"24h行情回顾报告生成失败: {str(e)}"
        print(f"[{datetime.now()}] {error_msg}")
        
        return {
            'success': False,
            'message': error_msg,
            'error': str(e)
        }
        
    finally:
        db.close()
