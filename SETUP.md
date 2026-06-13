# Setup Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Neo4j 5+ (optional, for connection graph features)
- OpenAI API key (user-provided)

## Backend Setup

1. **Create virtual environment:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your database and API keys
```

4. **Set up database:**
```bash
# Create database
createdb ethical_network

# Run migrations (after setting up Alembic)
alembic upgrade head
```

5. **Run backend:**
```bash
python run.py
# Or: uvicorn app.main:app --reload
```

Backend will be available at `http://localhost:8000`
API docs at `http://localhost:8000/api/docs`

## Frontend Setup

1. **Install dependencies:**
```bash
cd frontend
npm install
```

2. **Set up environment:**
```bash
cp .env.example .env.local
# Edit .env.local with API URL
```

3. **Run frontend:**
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Docker Setup (Alternative)

1. **Start all services:**
```bash
docker-compose up
```

This will start:
- PostgreSQL on port 5432
- Neo4j on ports 7474 (HTTP) and 7687 (Bolt)
- Backend on port 8000
- Frontend on port 3000

## Initial Configuration

1. **Add your OpenAI API key:**
   - Go to Settings page in the frontend
   - Enter your OpenAI API key
   - This key is stored per-user and used only for your requests

2. **Upload connections (optional):**
   - Go to Connections page
   - Upload a CSV file with your contacts
   - Format: name, email, title, company, relationship_type, relationship_strength

3. **Opt into marketplace (optional):**
   - Go to Marketplace page
   - Fill out your professional profile
   - Opt in to be discoverable

## API Endpoints

### Warm Introduction
- `POST /api/v1/warm-intro/find` - Find warm introduction path

### Expertise Discovery
- `GET /api/v1/expertise/discover` - Discover experts by keywords

### Outreach
- `POST /api/v1/outreach/generate` - Generate personalized outreach

### Marketplace
- `GET /api/v1/marketplace/profiles` - Get opt-in profiles
- `POST /api/v1/marketplace/opt-in` - Update opt-in profile
- `POST /api/v1/marketplace/opt-out` - Opt out

### Events
- `GET /api/v1/events/matches` - Get event matches
- `POST /api/v1/events/` - Create event

### Connections
- `GET /api/v1/connections/` - Get connections
- `POST /api/v1/connections/` - Add connection
- `POST /api/v1/connections/upload-csv` - Upload CSV

## Data Sources

The platform only uses:
- **Public GitHub profiles** (via GitHub API)
- **Public blogs and websites** (with explicit permission)
- **Conference speaker pages** (publicly listed)
- **User-uploaded contacts** (CSV/OAuth)
- **Opt-in marketplace profiles** (explicit consent)

## Security Notes

- OpenAI API keys are stored per-user (encrypted in production)
- Never guesses emails or phone numbers
- All data points have source URLs
- Opt-out requests are processed immediately
- No scraping of private/gated platforms

## Troubleshooting

### Backend won't start
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Check Neo4j connection (optional)

### Frontend can't connect to backend
- Verify NEXT_PUBLIC_API_URL in .env.local
- Check CORS settings in backend
- Ensure backend is running

### Neo4j connection issues
- Neo4j is optional - connection graph features will be limited if unavailable
- Check NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD in .env

