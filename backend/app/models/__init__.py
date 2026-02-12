"""数据库模型包"""

from app.models.gold_price import GoldPrice
from app.models.technical_indicators import TechnicalIndicator
from app.models.macro_data import MacroData
from app.models.ai_reports import AIReport
from app.models.gld_holdings import GLDHolding
from app.models.iau_holdings import IAUHolding
from app.models.cot_report import COTReport
from app.models.gpr_data import GPRData

__all__ = ["GoldPrice", "TechnicalIndicator", "MacroData", "AIReport", "GLDHolding", "IAUHolding", "COTReport", "GPRData"]
