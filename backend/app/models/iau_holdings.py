from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class IAUHolding(Base):
    """IAU持仓数据表"""
    __tablename__ = "iau_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    nav_per_share = Column(Float, nullable=True)
    ex_dividends = Column(Float, nullable=True)
    shares_outstanding = Column(Float, nullable=True)
    total_nav = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_date', 'date'),
    )
