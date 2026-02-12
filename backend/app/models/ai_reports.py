from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class AIReport(Base):
    """AI分析报告表"""
    __tablename__ = "ai_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String(30), nullable=False, index=True)  # technical/fundamental/news/capital/review/comprehensive
    language = Column(String(10), nullable=False, index=True)  # zh/en
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)  # 生成时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 创建复合索引，提高查询效率
    __table_args__ = (
        Index('idx_report_type_language_timestamp', 'report_type', 'language', 'timestamp'),
    )
