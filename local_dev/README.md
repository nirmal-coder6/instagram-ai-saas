# Local Development Setup Guide

## Windows Development Environment Setup

### Prerequisites

1. **Python 3.12+** - Download from python.org
2. **PostgreSQL 15+** - Download from postgresql.org
3. **Redis** - Download from redis.io or use WSL
4. **ngrok** - Download from ngrok.com
5. **VS Code** - Download from code.visualstudio.com

### Step 1: Python Setup

```powershell
# Create project directory
cd C:\Users\Nirmal\Desktop\Bots
mkdir Instagram
cd Instagram

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate

# Upgrade pip
python -m pip install --upgrade pip
```

### Step 2: Install Dependencies

```powershell
# Install requirements
pip install -r requirements.txt
```

### Step 3: PostgreSQL Setup

1. Install PostgreSQL from https://www.postgresql.org/download/windows/
2. During installation, set:
   - Port: 5432
   - Username: postgres
   - Password: postgres

3. Create database:

```powershell
# Connect to PostgreSQL
psql -U postgres -c "CREATE DATABASE instagram_ai;"
```

Or use pgAdmin (included with PostgreSQL).

### Step 4: Redis Setup

**Option A: Windows Native (Redis for Windows)**
- Download from https://github.com/microsoftarchive/redis/releases
- Run `redis-server.exe`

**Option B: WSL (Recommended)**
- Install WSL: `wsl --install`
- Install Redis: `sudo apt install redis-server`
- Run Redis: `redis-server`

### Step 5: Environment Variables

```powershell
# Copy example env file
copy .env.example .env
```

Edit `.env` with your values:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/instagram_ai
REDIS_URL=redis://localhost:6379/0
OPENCODE_ZEN_API_KEY=your_api_key
WEBHOOK_VERIFY_TOKEN=verify_token_123
```

### Step 6: Database Initialization

```powershell
# Initialize database tables
python -c "from backend.database import init_db; init_db()"
```

### Step 7: ngrok Setup (for Webhooks)

1. Download ngrok from https://ngrok.com/download
2. Extract and add to PATH
3. Authenticate: `ngrok config add-authtoken YOUR_TOKEN`
4. Start tunnel:

```powershell
# Start ngrok for port 8000
ngrok http 8000
```

5. Copy the ngrok URL (e.g., https://abc123.ngrok.io)
6. Update your Instagram App webhook URL to: `https://abc123.ngrok.io/api/v1/webhook/instagram`

### Step 8: Running the Application

**Terminal 1 - Backend:**
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
.\venv\Scripts\activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Worker:**
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
.\venv\Scripts\Activate
rq worker default automation ai
```

**Terminal 3 - ngrok:**
```powershell
ngrok http 8000
```

### Step 9: Testing

```powershell
# Test health endpoint
curl http://localhost:8000/health

# Test API docs
# Open http://localhost:8000/docs in browser

# Test AI service
curl -X POST http://localhost:8000/api/v1/chat/test -H "Content-Type: application/json" -d '{"message":"Hello"}'
```

## VS Code Debugging Setup

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["backend.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
            "cwd": "${workspaceFolder}",
            "console": "integratedTerminal"
        },
        {
            "name": "Python: RQ Worker",
            "type": "python",
            "request": "launch",
            "module": "rq",
            "args": ["worker", "default", "automation", "ai"],
            "cwd": "${workspaceFolder}",
            "console": "integratedTerminal"
        }
    ]
}
```

## Common Issues

1. **Database Connection Error**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in .env

2. **Redis Connection Error**
   - Check Redis is running
   - Verify REDIS_URL in .env

3. **Webhooks Not Working**
   - Verify ngrok is running
   - Check WEBHOOK_VERIFY_TOKEN matches in .env and Instagram App

4. **AI Not Responding**
   - Check OPENCODE_ZEN_API_KEY is set
   - Test with /api/v1/chat/test endpoint