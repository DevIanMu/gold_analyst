from sqlalchemy import Column, Integer, Float, DateTime, Index, func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class COTReport(Base):
    """COT报告数据表"""
    __tablename__ = "cot_reports"

    id = Column(Integer, primary_key=True, index=True)
    report_date = Column(DateTime, nullable=False, index=True)
    
    producer_merchant_open_interest = Column(Float, nullable=True)
    producer_merchant_long = Column(Float, nullable=True)
    producer_merchant_short = Column(Float, nullable=True)
    
    swap_dealers_open_interest = Column(Float, nullable=True)
    swap_dealers_long = Column(Float, nullable=True)
    swap_dealers_short = Column(Float, nullable=True)
    
    managed_money_open_interest = Column(Float, nullable=True)
    managed_money_long = Column(Float, nullable=True)
    managed_money_short = Column(Float, nullable=True)
    
    other_reportables_open_interest = Column(Float, nullable=True)
    other_reportables_long = Column(Float, nullable=True)
    other_reportables_short = Column(Float, nullable=True)
    
    nonreportable_open_interest = Column(Float, nullable=True)
    nonreportable_long = Column(Float, nullable=True)
    nonreportable_short = Column(Float, nullable=True)
    
    commercial_long = Column(Float, nullable=True)
    commercial_short = Column(Float, nullable=True)
    commercial_net = Column(Float, nullable=True)
    
    all_long = Column(Float, nullable=True)
    all_short = Column(Float, nullable=True)
    all_open_interest = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_report_date', 'report_date'),
    )
