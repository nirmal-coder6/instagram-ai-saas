# Instagram AI SaaS Platform - Local Development

## Overview

Production-grade Instagram AI automation platform for local development and testing.

### Features

- **Auto DM System**: Receive and send Instagram DMs
- **AI Chatbot**: OpenCode Zen powered responses
- **Comment Automation**: Trigger-based auto replies
- **Keyword Triggers**: Configurable keyword-based automation
- **Lead Qualification**: AI-powered lead scoring
- **Queue Workers**: Redis-based background processing
- **Webhook Support**: Local ngrok/CF tunnel integration

## Tech Stack

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy
- **Database**: PostgreSQL 15+
- **Queue**: Redis + RQ
- **AI**: OpenCode Zen API (FREE models only)
- **Instagram**: Meta Graph API

## Quick Start

### 1. Environment Setup

```powershell
# Clone/create project directory
cd C:\Users\Nirmal\Desktop\Bots\Instagram

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
```

### 2. Start Services

**PostgreSQL:**
```powershell
# Install from https://www.postgresql.org/download/windows/
# Create database
psql -U postgres -c "CREATE DATABASE instagram_ai;"
```

**Redis:**
```powershell
# Option A: Windows native (download from redis.io)
redis-server

# Option B: WSL
wsl
sudo apt install redis-server
redis-server
```

**ngrok (for webhooks):**
```powershell
# Download from ngrok.com
ngrok http 8000
# Keep the ngrok URL (e.g., https://abc123.ngrok.io)
```

### 3. Configure .env

Edit `.env` with your values:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/instagram_ai
REDIS_URL=redis://localhost:6379/0
OPENCODE_ZEN_API_KEY=your_opencode_zen_api_key
INSTAGRAM_APP_ID=your_instagram_app_id
INSTAGRAM_APP_SECRET=your_instagram_app_secret
WEBHOOK_VERIFY_TOKEN=your_verify_token
```

### 4. Initialize Database

```powershell
# Option A: Auto-init
python -c "from backend.database import init_db; init_db()"

# Option B: Alembic migrations
alembic upgrade head
```

### 5. Run Application

**Terminal 1 - Backend:**
```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Worker:**
```powershell
rq worker default automation ai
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

## Testing

```powershell
# Run all tests
pytest

# Run with coverage
pytest --cov=backend tests/

# Test specific file
pytest tests/test_api.py -v
```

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
├── local_dev/         # Dev setup guides
├── scripts/           # Setup scripts
└── tests/             # Test files
```

## Instagram Webhook Setup

1. Install ngrok: `ngrok http 8000`
2. Note ngrok URL (e.g., `https://abc123.ngrok.io`)
3. Go to Meta Developer Portal
4. Create Instagram App with Webhooks product
5. Set callback URL: `https://abc123.ngrok.io/api/v1/webhook/instagram`
6. Set verify token (match `.env`)
7. Subscribe to:
   - `messages`
   - `messages_referrals`
   - `comments`

## VS Code Debugging

Open `.vscode/launch.json` for debug configurations:
- "Python: FastAPI Backend" - Run backend
- "Python: RQ Worker" - Run worker

## Common Issues

| Issue | Solution |
|-------|----------|
| PostgreSQL connection error | Check PostgreSQL is running on port 5432 |
| Redis connection error | Check Redis is running on port 6379 |
| Webhooks not working | Verify ngrok is running and URL is correct |
| AI not responding | Check OPENCODE_ZEN_API_KEY is set |

## Documentation

- API Docs: http://localhost:8000/docs (Swagger)
- ReDoc: http://localhost:8000/redoc

## License

Local Development Only - Not for Production