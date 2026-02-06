# SAFARNAMA - AI-Powered Travel Companion

SAFARNAMA is a comprehensive travel application that unifies trip planning, booking, navigation, safety alerts, and journaling into a single AI-powered conversational interface.

## 🌟 Features

- **AI Chat Companion** - Natural language trip planning using Groq LLM
- **Smart Itinerary Planning** - Multi-day trip planning with Google Maps integration
- **Booking & Payments** - Flight, hotel, and transport booking with Stripe integration
- **Safety & Alerts** - Real-time weather alerts and travel notifications
- **Travel Journal** - AI-powered journal with photo uploads and trip summaries
- **Beautiful UI** - IWC-inspired design with calm, trust-focused aesthetics

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with async support
- **LLM**: Groq API (llama3-70b-8192)
- **Database**: Supabase (PostgreSQL)
- **Maps**: Google Maps API
- **Payments**: Stripe
- **Weather**: OpenWeatherMap API

### Frontend (Next.js)
- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **State**: React Hooks
- **Auth**: Supabase Auth

## 📋 Prerequisites

Before you begin, ensure you have:
- Python 3.9+
- Node.js 18+
- API keys (see API.txt for complete list)

## 🚀 Quick Start

### 1. Clone the Repository

\`\`\`bash
cd safar_fin
\`\`\`

### 2. Backend Setup

\`\`\`bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\\venv\\Scripts\\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env and add your API keys
# GROQ_API_KEY, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, etc.

# Run the backend
python -m app.main
# or
uvicorn app.main:app --reload
\`\`\`

Backend will run on http://localhost:8000

### 3. Database Setup

1. Create a Supabase project at https://supabase.com
2. Run the migration file in Supabase SQL Editor:
   - Open `supabase/migrations/001_initial_schema.sql`
   - Copy and execute in Supabase SQL Editor
3. Update `.env` with your Supabase credentials

### 4. Frontend Setup

\`\`\`bash
cd frontend

# Install dependencies
npm install

# Copy environment file
copy .env.local.example .env.local

# Edit .env.local and add your API keys
# NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY, etc.

# Run the frontend
npm run dev
\`\`\`

Frontend will run on http://localhost:3000

## 🔑 Required API Keys

See `API.txt` for the complete list of required API keys. Critical keys for MVP:

1. **Groq API** - For LLM (https://console.groq.com/)
2. **Supabase** - Database, Auth, Storage (https://supabase.com/)
3. **Google Maps API** - Routing and places (https://console.cloud.google.com/)
4. **OpenWeatherMap** - Weather alerts (https://openweathermap.org/api)
5. **Stripe** - Payments (https://stripe.com/)

## 📁 Project Structure

\`\`\`
safar_fin/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Supabase client
│   │   ├── models/              # Pydantic models
│   │   ├── services/            # Business logic
│   │   │   ├── chat_service.py      # Groq LLM integration
│   │   │   ├── itinerary_service.py # Google Maps integration
│   │   │   ├── booking_service.py   # Stripe integration
│   │   │   ├── alerts_service.py    # Weather alerts
│   │   │   └── journal_service.py   # AI summaries
│   │   └── api/                 # API routes
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── app/
│   │   ├── layout.tsx           # Root layout
│   │   ├── page.tsx             # Homepage
│   │   ├── chat/                # Chat interface
│   │   └── globals.css          # Design system
│   ├── components/              # React components
│   ├── lib/
│   │   ├── supabase.ts          # Supabase client
│   │   └── api.ts               # API client
│   ├── package.json
│   └── .env.local
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql
├── API.txt                      # API keys documentation
├── prd.md                       # Product requirements
├── frd.md                       # Functional requirements
└── design_specs.md              # Design specifications
\`\`\`

## 🎨 Design System

The application follows an IWC-inspired design philosophy:

- **Primary Color**: Deep Navy / Midnight Blue (trust, reliability)
- **Secondary Color**: Sand / Off-white (openness, clarity)
- **Accent Color**: Teal / Forest Green (exploration, action)
- **Warning Color**: Muted Amber (alerts, caution)

### Typography
- **Headings**: Playfair Display (serif)
- **Body**: Inter (sans-serif)

## 🔐 Security

- Row Level Security (RLS) on all database tables
- API key encryption
- Secure payment processing via Stripe
- HTTPS in production
- Environment variable protection

## 📊 Database Schema

9 main tables:
- `users` - User profiles
- `user_preferences` - Travel preferences
- `trips` - Trip records
- `itineraries` - Day-by-day plans
- `bookings` - Booking records
- `wallet_documents` - Stored tickets
- `alerts` - Safety alerts
- `journals` - Travel journal entries
- `chat_history` - Conversation logs

All tables have RLS policies ensuring users only access their own data.

## 🧪 Testing

### Backend
\`\`\`bash
cd backend
pytest tests/ -v
\`\`\`

### Frontend
\`\`\`bash
cd frontend
npm run test
\`\`\`

## 🚢 Deployment

### Backend
- Deploy to Railway, Render, or AWS
- Set environment variables
- Run migrations

### Frontend
- Deploy to Vercel (recommended for Next.js)
- Set environment variables
- Configure domain

### Database
- Supabase handles hosting
- Run migrations via SQL Editor

## 📝 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 Contributing

This is a private project. For questions or issues, contact the development team.

## 📄 License

Proprietary - All rights reserved

## 🆘 Support

For issues or questions:
1. Check API.txt for API key requirements
2. Verify environment variables are set correctly
3. Ensure all services are running
4. Check logs for error messages

## 🎯 Roadmap

### Phase 1 (MVP) - ✅ Complete
- AI chat with Groq
- Trip planning
- Basic booking
- Weather alerts
- Travel journal

### Phase 2 (Planned)
- AR landmark discovery
- Community features
- Multi-modal chat (images, maps)
- Advanced personalization

### Phase 3 (Future)
- VR travel previews
- B2B tour operator portal
- Voice assistant integration
- Web3 rewards

## 🙏 Acknowledgments

- Design inspiration: IWC Global
- LLM: Groq
- Maps: Google Maps
- Database: Supabase
- Payments: Stripe
