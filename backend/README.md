# SAFARNAMA Backend

AI Travel Companion Backend - FastAPI + Supabase

## Quick Start

1. **Create virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

4. **Access:**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

## Project Structure

```
app/
├── main.py           # FastAPI entry point
├── core/             # Config, security, middleware
├── db/               # Supabase + repositories
├── integrations/     # External API adapters
├── domain/           # Business logic services
├── services/         # Cross-domain orchestration
├── api/              # HTTP endpoints
└── workers/          # Background jobs
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/v1/chat/message` | AI chat |
| `/api/v1/trips` | Trip management |
| `/api/v1/itinerary` | Route planning |
| `/api/v1/booking` | Reservations |
| `/api/v1/alerts` | Safety alerts |
| `/api/v1/journal` | Travel diary |
| `/api/v1/wallet` | Documents |

## Phase 1 MVP Features
- ✅ AI Chat (Groq LLM)
- ✅ Trip Management
- ✅ Itinerary Generation
- ✅ OpenStreetMap Routing
- ✅ Weather Alerts
- ✅ Travel Journal
- ✅ Document Wallet
