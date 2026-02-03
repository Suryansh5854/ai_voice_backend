# models.py
import enum
from sqlalchemy import Column, String, Integer, Enum as SqlEnum, DateTime
from sqlalchemy.sql import func
from database import Base

# The 5 states required by the prompt
class CallState(str, enum.Enum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    PROCESSING_AI = "PROCESSING_AI"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"

class Call(Base):
    __tablename__ = "calls"

    # We use the call_id string (e.g., "call_123") as the primary key
    id = Column(String, primary_key=True, index=True)
    
    # Track the last sequence number we processed
    last_sequence = Column(Integer, default=0)
    
    # State Machine
    status = Column(SqlEnum(CallState), default=CallState.IN_PROGRESS)
    
    # Timestamps are good practice
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())