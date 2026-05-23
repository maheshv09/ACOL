from sqlalchemy import Column, Integer, String, Float, DateTime
from src.database import Base
import datetime

class RequestLog(Base):
    __tablename__ = "request_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    model_requested = Column(String, index=True)
    model_routed = Column(String, index=True)
    task_type = Column(String)
    complexity_score = Column(Float)
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    total_tokens = Column(Integer)
    cost = Column(Float)
    latency_ms = Column(Float)
