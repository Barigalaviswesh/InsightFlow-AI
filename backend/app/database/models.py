from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from backend.app.database.database import Base


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String(255), nullable=False)

    rows = Column(Integer)

    columns = Column(Integer)

    missing_values = Column(Integer)

    duplicate_rows = Column(Integer)

    insights = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)