# Instagram AI SaaS Platform - Local Development Version

## Project Overview
- **Project Name**: Instagram AI Automation SaaS
- **Type**: Local Development System (Production-Grade)
- **Core Functionality**: AI-powered Instagram automation with DM, comment automation, and lead qualification
- **Target Users**: Developers testing Instagram automation locally

## Tech Stack

### Backend
- Python 3.12+
- FastAPI + Uvicorn
- PostgreSQL + SQLAlchemy + Alembic
- Redis + RQ (Redis Queue)
- Pydantic v2
- Loguru logging

### AI
- **ONLY**: OpenCode Zen API with FREE models
- No paid providers (OpenAI, Anthropic, Gemini, etc.)

### Instagram
- Official Meta Graph API
- Webhook-based real-time processing

## Implemented Features

### 1. Auto DM System ✅
- Receive and send Instagram DMs
- Keyword-triggered automated responses
- AI-powered chatbot replies

### 2. AI Chatbot ✅
- OpenCode Zen integration
- Conversation memory system
- Lead qualification logic
- Custom prompt management

### 3. Comment Automation ✅
- Comment-triggered DM system
- Keyword detection in comments
- Auto-reply infrastructure

### 4. Queue Workers ✅
- Redis-based job queue (RQ)
- Background processing
- Dedicated queues for automation and AI tasks

### 5. Database Models ✅
- Users
- Instagram Accounts
- Conversations
- Messages
- Campaigns
- Automations
- AI Prompts
- Leads
- Webhook Logs
- AI Logs
- Conversation Memories

## Local Setup Requirements

### Windows Development
- Python 3.12+ venv
- PostgreSQL 15+ (local)
- Redis (local or WSL)
- ngrok for webhook tunneling
- VS Code with debug configs

### Environment Variables
```
DATABASE_URL=postgresql://user:pass@localhost:5432/instagram_ai
REDIS_URL=redis://localhost:6379/0
OPENCODE_ZEN_API_KEY=your_key
INSTAGRAM_APP_ID=your_app_id
INSTAGRAM_APP_SECRET=your_secret
WEBHOOK_VERIFY_TOKEN=your_verify_token
```

## API Endpoints

### Health & Status
- `GET /health` - Health check
- `GET /` - Root info

### Users
- `GET /api/v1/users/` - List users
- `GET /api/v1/users/{id}` - Get user
- `POST /api/v1/users/` - Create user
- `PUT /api/v1/users/{id}` - Update user

### Conversations
- `GET /api/v1/conversations/` - List conversations
- `GET /api/v1/conversations/{id}` - Get conversation
- `GET /api/v1/conversations/{id}/messages` - Get messages
- `PUT /api/v1/conversations/{id}` - Update conversation

### Automations
- `GET /api/v1/automations/` - List automations
- `GET /api/v1/automations/{id}` - Get automation
- `POST /api/v1/automations/` - Create automation
- `PUT /api/v1/automations/{id}` - Update automation

### AI Prompts
- `GET /api/v1/ai-prompts/` - List prompts
- `GET /api/v1/ai-prompts/{id}` - Get prompt
- `POST /api/v1/ai-prompts/` - Create prompt

### Chat
- `POST /api/v1/chat/send` - Send message (AI response)
- `POST /api/v1/chat/test` - Test AI chatbot

### Webhooks
- `GET /api/v1/webhook/instagram` - Webhook verification
- `POST /api/v1/webhook/instagram` - Webhook events

## Acceptance Criteria

1. ✅ Backend runs locally on http://localhost:8000
2. ✅ PostgreSQL connects and creates tables
3. ✅ Redis queue processes jobs
4. ✅ OpenCode Zen AI responds to messages
5. ✅ Instagram webhooks reach localhost via ngrok
6. ✅ API endpoints testable with curl/Postman
7. ✅ Worker processes background jobs
8. ✅ All features testable locally

## Project Structure
```
instagram_ai_saas/
├── backend/
│   ├── api/           # API routes
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas
│   ├── services/      # Business logic
│   ├── workers/       # Background workers
│   └── utils/        # Utilities
├── alembic/           # Database migrations
├── docker/            # Docker configs (dev)
├── local_dev/         # Dev setup guides + VS Code config
├── scripts/           # Setup scripts
└── tests/             # Test files
```

## Status: COMPLETE ✅

Local development version is ready for testing.