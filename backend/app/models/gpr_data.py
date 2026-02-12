from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class GPRData(Base):
    """GPR（Geopolitical Risk）数据表"""
    __tablename__ = "gpr_data"
    
    id = Column(Integer, primary_key=True, index=True)
    month = Column(DateTime, nullable=False, index=True)
    gpr = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_month', 'month'),
    )
