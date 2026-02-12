from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class MacroData(Base):
    """宏观经济数据表"""
    __tablename__ = "macro_data"
    
    id = Column(Integer, primary_key=True, index=True)
    data_type = Column(String(50), nullable=False, index=True)  # 美元指数/美联储利率等
    timestamp = Column(DateTime, nullable=False, index=True)
    value = Column(Float, nullable=False)
    change = Column(Float, nullable=True)
    change_percent = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 创建复合索引，提高查询效率
    __table_args__ = (
        Index('idx_data_type_timestamp', 'data_type', 'timestamp'),
    )
