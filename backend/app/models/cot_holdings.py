from sqlalchemy import Column, Integer, String, Float, DateTime, Index, func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class COTHolding(Base):
    """COT持仓数据表"""
    __tablename__ = "cot_holdings"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    code = Column(String(20), nullable=False, index=True)
    commodity = Column(String(100), nullable=False)
    exchange = Column(String(100), nullable=False)
    
    open_interest = Column(Integer, nullable=True)
    
    producer_merchant_long = Column(Integer, nullable=True)
    producer_merchant_short = Column(Integer, nullable=True)
    
    swap_dealer_long = Column(Integer, nullable=True)
    swap_dealer_short = Column(Integer, nullable=True)
    swap_dealer_spreading = Column(Integer, nullable=True)
    
    managed_money_long = Column(Integer, nullable=True)
    managed_money_short = Column(Integer, nullable=True)
    managed_money_spreading = Column(Integer, nullable=True)
    
    other_reportables_long = Column(Integer, nullable=True)
    other_reportables_short = Column(Integer, nullable=True)
    other_reportables_spreading = Column(Integer, nullable=True)
    
    nonreportable_long = Column(Integer, nullable=True)
    nonreportable_short = Column(Integer, nullable=True)
    
    commercial_long = Column(Integer, nullable=True)
    commercial_short = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_date', 'date'),
        Index('idx_code_date', 'code', 'date'),
    )
