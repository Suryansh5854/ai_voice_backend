# ai_service.py
import asyncio
import random
import logging

logger = logging.getLogger(__name__)

class MockAIService:
    async def transcribe(self, call_id: str, audio_content: str):
        """
        Simulates a flaky external API.
        Returns Transcription AND Sentiment.
        """
        # Simulate Latency
        delay = random.uniform(1, 3)
        await asyncio.sleep(delay)

        # Simulate Failure (25% chance)
        if random.random() < 0.25:
            logger.error(f"⚠️ AI Service Flaked out for {call_id} (503)")
            raise Exception("503 Service Unavailable")

        # Return structured data (Transcription + Sentiment)
        return {
            "transcription": f"This is the transcribed text for {call_id}.",
            "sentiment": random.choice(["POSITIVE", "NEUTRAL", "NEGATIVE"]),
            "confidence": 0.95
        }

    async def process_with_retry(self, call_id: str, text_data: str):
        """
        Exponential Backoff Retry Strategy.
        """
        max_retries = 5
        base_delay = 1

        for attempt in range(1, max_retries + 1):
            try:
                result = await self.transcribe(call_id, text_data)
                return result
            except Exception as e:
                wait_time = base_delay * (2 ** (attempt - 1))
                logger.warning(f"🔄 Retry {attempt}/{max_retries} for {call_id} in {wait_time}s...")
                await asyncio.sleep(wait_time)
        
        raise Exception("Max retries exceeded")