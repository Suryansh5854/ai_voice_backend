from pydantic import BaseModel

class AudioPacket(BaseModel):
    sequence: int
    data: str
    timestamp: float