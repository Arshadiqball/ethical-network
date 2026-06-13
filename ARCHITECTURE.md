# Architecture Overview

## System Design

### Backend (FastAPI)

**Structure:**
```
backend/
├── app/
│   ├── api/v1/endpoints/    # API route handlers
│   ├── core/                 # Core utilities (config, database, validation)
│   ├── models/               # SQLAlchemy database models
│   ├── schemas/              # Pydantic request/response schemas
│   └── services/             # Business logic modules
├── alembic/                  # Database migrations
└── requirements.txt
```

**Key Components:**
- **FastAPI**: Modern async web framework
- **SQLAlchemy**: ORM for PostgreSQL
- **Neo4j**: Graph database for connection mapping
- **OpenAI**: AI-powered message generation
- **Pydantic**: Data validation

### Frontend (Next.js)

**Structure:**
```
frontend/
├── app/                      # Next.js 13+ app directory
│   ├── page.tsx              # Home page
│   ├── [module]/page.tsx     # Module pages
│   └── layout.tsx            # Root layout
├── components/                # React components
└── lib/                      # Utilities (API client)
```

**Key Technologies:**
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Axios**: HTTP client

## Module Architecture

### Module 1: Warm Introduction Engine

**Flow:**
1. User provides target (name, company, role)
2. System queries connection graph (Neo4j)
3. Finds mutual connections and shortest path
4. Ranks connectors by relationship strength
5. Generates intro message using OpenAI
6. Returns path with confidence score

**Data Sources:**
- User-uploaded contacts (CSV/OAuth)
- Connection graph (Neo4j)

### Module 2: Public Expertise Graph

**Flow:**
1. User searches by expertise keywords
2. System queries public sources:
   - GitHub API (public profiles)
   - Public blogs/websites
   - Conference speaker pages
3. Extracts expertise, validates data
4. Cross-verifies from multiple sources
5. Returns ranked profiles with confidence scores

**Data Sources:**
- GitHub API (public only)
- Public websites (explicitly public)
- Conference pages (publicly listed)

### Module 3: Contextual Outreach Assistant

**Flow:**
1. User selects target profile
2. System gathers recent public activity
3. Analyzes alignment points
4. Generates personalized message (OpenAI)
5. Suggests contact method and follow-up

**Data Sources:**
- Profile data (from Module 2)
- Recent GitHub activity
- Public blog posts

### Module 4: Opt-In Network Marketplace

**Flow:**
1. Users opt in with profile data
2. System stores consent-based profiles
3. Other users search/filter by criteria
4. Returns only opted-in profiles
5. Supports opt-out (GDPR compliance)

**Data Sources:**
- User-provided opt-in profiles
- Explicit consent required

### Module 5: AI-Matched Networking Events

**Flow:**
1. Events created with matching criteria
2. System matches users by:
   - Expertise alignment
   - Goals alignment
   - Availability
3. Generates icebreakers (OpenAI)
4. Groups users for sessions
5. Provides follow-up suggestions

**Data Sources:**
- User profiles (opt-in)
- Event definitions
- Matching algorithms

## Data Flow

### Standard Profile Format

```json
{
  "profile_id": "uuid",
  "name": "John Doe",
  "title": "Senior Engineer",
  "company": "Acme Corp",
  "location": "San Francisco, CA",
  "expertise": ["Python", "AI", "ML"],
  "contacts": {
    "email": null,  // Never guessed
    "website": "https://johndoe.com",
    "linkedin": "https://linkedin.com/in/johndoe",
    "github": "https://github.com/johndoe",
    "twitter": "https://twitter.com/johndoe"
  },
  "networking_opportunities": {
    "warm_intro": true,
    "opt_in_profile": false,
    "event_match": true
  },
  "confidence_score": 0.85,
  "sources": [
    {
      "source_type": "github",
      "source_url": "https://github.com/johndoe",
      "verified": true
    }
  ],
  "last_verified_at": "2024-01-15T10:00:00Z"
}
```

## Security & Compliance

### Data Privacy
- **No email guessing**: Only uses explicitly provided emails
- **Source verification**: Every data point has a source URL
- **Opt-out support**: Immediate data removal on request
- **Consent-based**: Marketplace requires explicit opt-in

### API Security
- **User API keys**: Stored per-user (encrypted in production)
- **JWT authentication**: (To be implemented)
- **CORS protection**: Configured allowed origins
- **Rate limiting**: (To be implemented)

### Ethical Guidelines
- **No scraping**: Only public APIs and consented data
- **Accuracy first**: Rejects uncertain data
- **Transparency**: All sources visible to users
- **GDPR compliant**: Full opt-out and data removal

## Scalability Considerations

### Database
- **PostgreSQL**: Primary data store (scales horizontally)
- **Neo4j**: Connection graph (can cluster)
- **Indexing**: On profile fields, expertise, confidence scores

### Caching
- **Profile cache**: Redis (to be implemented)
- **API responses**: Cache public data queries
- **Connection graph**: Cache frequent queries

### API
- **Async operations**: FastAPI async endpoints
- **Background tasks**: Celery for long-running operations
- **Rate limiting**: Per-user API limits

### Frontend
- **Static generation**: Next.js SSG for public pages
- **API optimization**: Request batching, pagination
- **CDN**: Static assets via CDN

## Deployment

### Production Checklist
- [ ] Set up PostgreSQL production database
- [ ] Configure Neo4j cluster (optional)
- [ ] Set up Redis for caching
- [ ] Configure environment variables
- [ ] Set up SSL/TLS certificates
- [ ] Implement JWT authentication
- [ ] Add rate limiting
- [ ] Set up monitoring (Sentry, DataDog)
- [ ] Configure backup strategy
- [ ] Set up CI/CD pipeline

### Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- `NEO4J_URI`: Neo4j connection string
- `SECRET_KEY`: JWT secret key
- `OPENAI_API_KEY`: (User-provided, per-user)
- `GITHUB_API_TOKEN`: (Optional, for rate limits)

## Monitoring & Logging

### Metrics to Track
- API response times
- Database query performance
- OpenAI API usage (per user)
- Profile confidence scores
- Opt-in/opt-out rates
- Event match success rates

### Logging
- All data source queries (for audit)
- Profile creation/updates
- Opt-out requests
- API errors
- Security events

