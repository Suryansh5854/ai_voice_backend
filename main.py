# main.py
import logging
import json
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, BackgroundTasks, status, WebSocket, WebSocketDisconnect
from sqlalchemy.future import select

# Custom modules
from schemas import AudioPacket
from database import engine, Base, AsyncSessionLocal
from models import Call, CallState
from ai_service import MockAIService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- WEBSOCKET MANAGER (For Supervisor Dashboard) ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        """Sends a message to all connected supervisors"""
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()
ai_client = MockAIService()

# --- LIFESPAN & APP ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("🚀 Database connected and tables created!")
    yield

app = FastAPI(lifespan=lifespan)

# --- BACKGROUND TASKS ---

async def process_audio_packet(call_id: str, packet: AudioPacket):
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(select(Call).filter(Call.id == call_id))
            call_obj = result.scalars().first()

            if not call_obj:
                call_obj = Call(id=call_id, last_sequence=0, status=CallState.IN_PROGRESS)
                db.add(call_obj)
                await db.flush() 

            expected_seq = call_obj.last_sequence + 1
            if packet.sequence != expected_seq:
                logger.warning(f"⚠️ SEQUENCE WARNING for {call_id}: Expected {expected_seq}, got {packet.sequence}.")
            else:
                call_obj.last_sequence = packet.sequence

            await db.commit()
        except Exception as e:
            logger.error(f"❌ Error processing packet: {e}")
            await db.rollback()

async def run_ai_pipeline(call_id: str):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Call).filter(Call.id == call_id))
        call_obj = result.scalars().first()
        
        if not call_obj: return

        call_obj.status = CallState.PROCESSING_AI
        await db.commit()
        
        # Notify Dashboard: Processing Started
        await manager.broadcast({"event": "status_update", "call_id": call_id, "status": "PROCESSING_AI"})
        
        try:
            # 1. Orchestrate: Call AI Service
            ai_result = await ai_client.process_with_retry(call_id, "Sample Audio")
            
            # 2. Store Results
            logger.info(f"✅ AI Success: {ai_result}")
            call_obj.status = CallState.COMPLETED
            
            # 3. Notify Dashboard: Success with Sentiment
            await manager.broadcast({
                "event": "call_completed",
                "call_id": call_id,
                "sentiment": ai_result["sentiment"],
                "transcription": ai_result["transcription"]
            })
            
        except Exception as e:
            logger.error(f"❌ AI Failed: {e}")
            call_obj.status = CallState.FAILED
            await manager.broadcast({"event": "status_update", "call_id": call_id, "status": "FAILED"})
        
        await db.commit()

# --- HTTP ENDPOINTS ---

@app.post("/v1/call/stream/{call_id}", status_code=status.HTTP_202_ACCEPTED)
async def ingest_audio_stream(call_id: str, packet: AudioPacket, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_audio_packet, call_id, packet)
    return {"message": "Packet queued"}

@app.post("/v1/call/{call_id}/finish", status_code=status.HTTP_200_OK)
async def finish_call(call_id: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(run_ai_pipeline, call_id)
    return {"message": "Call finished. AI processing started."}

# --- WEBSOCKET ENDPOINT ---
@app.websocket("/ws/dashboard")
async def websocket_dashboard(websocket: WebSocket):
    """
    Simulates a Real-Time Supervisor Dashboard.
    Connect to this to see live updates of calls finishing!
    """
    await manager.connect(websocket)
    try:
        while True:
            # Just keep the connection open to receive broadcasts
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)