# tests.py
import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from main import app  # Import your FastAPI app

# This allows us to use "await" inside tests
@pytest.mark.asyncio
async def test_ingest_packet():
    """
    Simple "Happy Path" test: Does the API accept a packet?
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post(
            "/v1/call/stream/test_call_001",
            json={"sequence": 1, "data": "test_audio", "timestamp": 100.0}
        )
    assert response.status_code == 202
    assert response.json() == {"message": "Packet queued"}

@pytest.mark.asyncio
async def test_race_condition():
    """
    The "Stress Test": Send Packet 1 and Packet 2 at the EXACT same time.
    Goal: Ensure the database doesn't lock up or crash.
    """
    call_id = "race_call_999"
    
    packet_1 = {"sequence": 1, "data": "chunk_1", "timestamp": 100.0}
    packet_2 = {"sequence": 2, "data": "chunk_2", "timestamp": 100.1}

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # asyncio.gather runs these two functions concurrently (in parallel)
        response1, response2 = await asyncio.gather(
            ac.post(f"/v1/call/stream/{call_id}", json=packet_1),
            ac.post(f"/v1/call/stream/{call_id}", json=packet_2)
        )

    # Both requests should be accepted immediately (Non-blocking)
    assert response1.status_code == 202
    assert response2.status_code == 202
    
    print("\n✅ Race Condition Test Passed: Both packets accepted concurrently.")