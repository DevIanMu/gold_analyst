from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class GLDHolding(Base):
    """GLD持仓数据表"""
    __tablename__ = "gld_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    gld_close = Column(Float, nullable=True)
    nav_per_gld_in_gold = Column(Float, nullable=True)
    nav_share_1030am = Column(Float, nullable=True)
    indicative_price_415pm = Column(Float, nullable=True)
    bid_ask_midpoint_415pm = Column(Float, nullable=True)
    premium_discount = Column(Float, nullable=True)
    daily_share_volume = Column(Float, nullable=True)
    total_nav_ounces = Column(Float, nullable=True)
    total_nav_tonnes = Column(Float, nullable=True)
    total_nav_value = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_date', 'date'),
    )
