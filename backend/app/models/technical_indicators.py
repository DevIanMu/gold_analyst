from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Index
from sqlalchemy.sql import func
from app.database import Base


class TechnicalIndicator(Base):
    """技术指标数据表"""
    __tablename__ = "technical_indicators"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    indicator_type = Column(String(20), nullable=False)  # MACD/RSI/KDJ/MA
    period = Column(String(10), nullable=False, index=True)  # 1h/4h/1d
    value = Column(JSON, nullable=False)  # 指标值，JSON格式
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 创建复合索引，提高查询效率
    __table_args__ = (
        Index('idx_timestamp_period_type', 'timestamp', 'period', 'indicator_type'),
    )
