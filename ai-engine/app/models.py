from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class RequestLog(Base):
    __tablename__ = "request_logs"

    id = Column(Integer, primary_key=True, index=True)
    query = Column(String, nullable=False)
    model = Column(String, nullable=False)
    cache_hit = Column(Boolean, default=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    latency_ms = Column(Float, nullable=False)
    estimated_cost = Column(Float, default=0.0, nullable=False)