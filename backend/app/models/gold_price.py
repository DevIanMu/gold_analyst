from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class GoldPrice(Base):
    """黄金行情数据表"""
    __tablename__ = "gold_price"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    period = Column(String(10), nullable=False, index=True)  # 1h/4h/1d
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 创建复合索引，提高查询效率
    __table_args__ = (
        Index('idx_timestamp_period', 'timestamp', 'period'),
    )
