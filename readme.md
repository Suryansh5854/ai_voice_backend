# AI Voice Backend Microservice

This is a **FastAPI microservice** designed to ingest audio metadata streams, manage call states via a **PostgreSQL-backed state machine**, and orchestrate **asynchronous AI transcription with sentiment analysis**.

Built as part of the **Backend Intern (Voice & AI Team) Evaluation**.

---

## 🚀 Key Features

- **Non-Blocking Ingestion**  
  `POST /v1/call/stream/{call_id}` responds in **< 50ms** (`HTTP 202 Accepted`) while processing data in the background.

- **Packet Ordering Logic**  
  Validates sequence numbers and logs warnings for missing or out-of-order packets **without crashing the stream**.

- **State Machine Management**  
  Tracks call lifecycle using PostgreSQL:


- **Resilient AI Orchestration**
- Simulates a *flaky* external AI API (**25% failure rate**)
- Implements **Exponential Backoff** retry strategy
- Performs **Sentiment Analysis** (`Positive / Neutral / Negative`) alongside transcription

- **Real-Time Dashboard**
- WebSocket endpoint (`/ws/dashboard`)
- Broadcasts live updates to supervisors when a call finishes processing

- **Robust Testing**
- Integration tests using `asyncio`
- Validates race condition handling under concurrent load

---

## 🧰 Tech Stack

- **Framework:** FastAPI (Python 3.8+)
- **Database:** PostgreSQL (Async via `asyncpg`)
- **ORM:** SQLAlchemy (Async Engine)
- **Testing:** Pytest, HTTPX

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.8 or higher
- PostgreSQL installed and running

### Installation

```bash
# Clone the repository (or unzip)
cd ai_voice_backend

# Create a virtual environment
python -m venv myenv

# Activate the environment
# Linux / macOS
source myenv/bin/activate

# Windows
myenv\Scripts\activate

# Install dependencies
pip install -r requirements.txt


# 🗄️ Database Configuration

Ensure your PostgreSQL server is running.

Create the database:

CREATE DATABASE ai_voice_db;


Update credentials in database.py:

DATABASE_URL = "postgresql+asyncpg://postgres:yourpassword@localhost/ai_voice_db"

# ▶️ Running the Service

Start the server with auto-reload enabled:

uvicorn main:app --reload


The API will be available at:
👉 http://127.0.0.1:8000

# 📡 API Endpoints
HTTP Endpoints
Method	Endpoint	Description
POST	/v1/call/stream/{call_id}	Ingests a packet, validates order, returns 202 Accepted immediately
POST	/v1/call/{call_id}/finish	Marks call as finished and triggers background AI processing
GET	/docs	Interactive Swagger UI
WebSocket Endpoint
Endpoint	Description
/ws/dashboard	Receives real-time JSON broadcasts when calls complete

# 🧪 Testing

Run the integration test suite, including the race-condition stress test:

pytest tests.py -v

# 📁 Project Structure
ai_voice_backend/
│
├── main.py        # API endpoints, background tasks, WebSocket manager
├── models.py     # Database schema and Call State Machine
├── schemas.py    # Pydantic models for strict data validation
├── ai_service.py # Mock AI service with exponential backoff & sentiment analysis
├── database.py   # Async PostgreSQL configuration
└── tests.py      # Integration tests (Happy Path & Race Conditions)

