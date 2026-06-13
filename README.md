# Ethical Network - AI-Powered Professional Networking Platform

An enterprise-grade AI networking platform that helps users grow high-quality professional networks through warm introductions, public expertise discovery, contextual outreach, opt-in networking, and AI-matched events.

## Core Principles

1. **No Scraping**: Only uses publicly available, consented, or user-provided data
2. **Source Verification**: Every data point has a source URL
3. **Accuracy First**: Rejects uncertain data
4. **Opt-Out Support**: Full data removal capabilities
5. **Ethical Networking**: Focus on growth, not lead harvesting

## Architecture

- **Backend**: FastAPI (Python) - `/backend`
- **Frontend**: Next.js (TypeScript) - `/frontend`
- **Database**: PostgreSQL with connection graph support
- **AI**: OpenAI API (user-provided keys)

## Modules

1. **Warm Introduction Engine**: Identifies mutual connectors for introductions
2. **Public Expertise Graph**: Discovers experts from public sources (GitHub, blogs, conferences)
3. **Contextual Outreach Assistant**: Generates personalized, value-driven messages
4. **Opt-In Network Marketplace**: Consent-based professional directory
5. **AI-Matched Networking Events**: Intelligent event and session matching

## Getting Started

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

See `.env.example` files in backend and frontend directories.

## License

Proprietary - Enterprise Use

