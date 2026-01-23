# Smart Interview Scheduler

AI-powered Interview Scheduling & Candidate Communication Agent with WhatsApp integration.

## Overview

This application provides an intelligent interview scheduling system that uses WhatsApp as the primary communication channel with candidates. It features AI-powered availability extraction, conflict-free schedule generation, and a professional recruiter dashboard.

## Project Structure

```
├── server/                 # FastAPI backend
│   ├── main.py            # API endpoints
│   ├── models.py          # Pydantic data models
│   ├── storage.py         # In-memory storage with mock data
│   ├── ai_service.py      # OpenAI integration for AI features
│   ├── scheduler.py       # Intelligent scheduling engine
│   └── whatsapp.py        # WhatsApp/Twilio integration
├── client/                 # React frontend
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── pages/         # Page components
│   │   ├── lib/           # API utilities
│   │   └── App.jsx        # Main app component
│   └── package.json
└── attached_assets/        # Reference files and screenshots
```

## Key Features

1. **WhatsApp Communication**: Bidirectional messaging with candidates via Twilio
2. **AI Availability Extraction**: Natural language processing to understand candidate availability
3. **Smart Scheduling**: Multi-round interview scheduling with conflict detection
4. **Recruiter Dashboard**: Professional admin interface for managing candidates

## Technology Stack

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: React + Vite + Tailwind CSS
- **AI**: OpenAI via Replit AI Integrations (no API key required)
- **Messaging**: Twilio WhatsApp API (optional)
- **Storage**: In-memory JSON (MVP scope)

## Running the Application

The application runs two services:
- Backend API on port 8000
- Frontend on port 5000 (proxied to backend)

## Interview Flow

1. Candidate applies → Status: Applied
2. Recruiter shortlists → Status: Shortlisted
3. Request availability → Status: Awaiting Availability
4. AI extracts time slots from candidate messages
5. Scheduler generates 3 conflict-free options
6. Candidate selects preferred option (A/B/C)
7. Interview confirmed → Status: Scheduled

## API Endpoints

- `GET /api/candidates` - List all candidates
- `GET /api/candidates/{id}` - Get candidate details
- `POST /api/candidates` - Create new candidate
- `POST /api/candidates/{id}/status` - Update candidate status
- `POST /api/candidates/{id}/simulate-response` - Test AI responses
- `GET /api/scheduled-interviews` - List all scheduled interviews
- `GET /api/interviewers` - List interviewer panel

## Environment Variables

- `TWILIO_ACCOUNT_SID` - Twilio account SID (optional)
- `TWILIO_AUTH_TOKEN` - Twilio auth token (optional)
- `TWILIO_PHONE_NUMBER` - Twilio WhatsApp number (optional)

Note: WhatsApp messaging works in simulation mode if Twilio credentials are not configured.

## Azure Deployment

Due to Replit's organization restrictions blocking external webhooks, the app can be deployed to Azure:

### Azure App Service (Recommended - Full App)
See `azure_app_service/README.md` for complete deployment instructions.
- Hosts the entire app (frontend + backend + webhook)
- Single deployment, simple setup
- Cost: ~$13/month on B1 tier

### Azure Functions (Webhook Only)
See `azure_functions/README.md` for webhook-only deployment.
- Only handles incoming WhatsApp messages
- Requires separate frontend/API hosting
