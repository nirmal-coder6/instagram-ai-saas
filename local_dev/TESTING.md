# Local Testing Guide

## Quick Test Commands

### 1. Test Imports
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
python -c "from backend.main import app; print(f'App loaded: {len(app.routes)} routes')"
```

### 2. Start Backend (Terminal 1)
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Test API Endpoints

**Health Check:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health -Method GET | ConvertTo-Json
```

**Root Endpoint:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/ -Method GET | ConvertTo-Json
```

**List Users (should be empty):**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/users/ -Method GET
```

**Create User:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/users/ -Method POST `
    -ContentType "application/json" `
    -Body '{"email":"test@example.com","username":"testuser","password":"password123"}'
```

**List Automations:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/automations/ -Method GET
```

**List AI Prompts:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/ai-prompts/ -Method GET
```

**Create AI Prompt:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/ai-prompts/ -Method POST `
    -ContentType "application/json" `
    -Body '{
        "name":"Customer Support",
        "system_prompt":"You are a helpful customer support agent for an e-commerce brand. Keep responses friendly and under 3 sentences.",
        "temperature":0.7,
        "max_tokens":200
    }'
```

**Test Chat:**
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/chat/test -Method POST `
    -ContentType "application/json" `
    -Body '{"message":"Hello, how are you?"}'
```

### 4. Test Webhook Verification

```powershell
# With correct token
$uri = "http://localhost:8000/api/v1/webhook/instagram?hub.mode=subscribe&hub.verify_token=verify_token_123&hub.challenge=test123"
Invoke-RestMethod -Uri $uri -Method GET

# Should return: test123
```

### 5. Test Webhook Event (with curl)
```powershell
# Test webhook POST (will be logged but not fully processed without IG setup)
$body = @{
    object = "instagram"
    entry = @(
        @{
            id = "123456"
            time = 1234567890
            messaging = @(
                @{
                    sender = @{ id = "sender123" }
                    recipient = @{ id = "recipient123" }
                    timestamp = 1234567890
                    message = @{
                        mid = "msg123"
                        text = "Hello, I need help!"
                    }
                }
            )
        }
    )
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/webhook/instagram" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

### 6. Start Worker (Terminal 2)
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
rq worker default automation ai
```

### 7. Run Tests
```powershell
cd C:\Users\Nirmal\Desktop\Bots\Instagram
pytest tests/ -v
```

## ngrok Webhook Testing

### Setup ngrok
```powershell
# In a new terminal
ngrok http 8000

# Copy the https URL shown (e.g., https://abc123.ngrok.io)
```

### Configure Instagram App
1. Go to Meta Developer Portal
2. Select your Instagram App
3. Add Webhooks product
4. Callback URL: `https://abc123.ngrok.io/api/v1/webhook/instagram`
5. Verify Token: `verify_token_123` (match your .env)
6. Subscribe to:
   - `messages`
   - `messaging_referrals`
   - `comments`

### Test with Instagram
1. Send a DM to your connected Instagram account
2. Check ngrok terminal for incoming requests
3. Check database for new messages
4. Check Redis queue for pending jobs

## Database Testing

### Connect to PostgreSQL
```powershell
psql -U postgres -d instagram_ai

# List tables
\dt

# Check users
SELECT * FROM users;

# Check conversations
SELECT * FROM conversations;

# Check messages
SELECT * FROM messages;
```

### View Logs
```powershell
# If logging to file
type logs\app.log
```

## Redis Testing

### Check Redis
```powershell
redis-cli ping
# Should return: PONG

# Check queues
rq info
```

## Common Test Scenarios

### Scenario 1: Create User and IG Account
```powershell
# Create user
$user = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/" -Method POST `
    -ContentType "application/json" `
    -Body '{"email":"brand@example.com","username":"brandaccount","password":"securepass"}'

# Create IG account (need user ID from above)
$igAccount = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/instagram-accounts/" -Method POST `
    -ContentType "application/json" `
    -Body (@{
        user_id = $user.id
        instagram_user_id = "123456789"
        username = "brand_account"
    } | ConvertTo-Json)
```

### Scenario 2: Create Keyword Automation
```powershell
$automation = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/automations/" -Method POST `
    -ContentType "application/json" `
    -Body (@{
        instagram_account_id = 1
        name = "Product Inquiry"
        automation_type = "keyword_trigger"
        trigger_keywords = ["price", "cost", "buy", "purchase"]
        response_template = "Thanks for your interest! Check out our products at https://example.com/shop"
    } | ConvertTo-Json)
```

### Scenario 3: Create AI Chatbot Automation
```powershell
$automation = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/automations/" -Method POST `
    -ContentType "application/json" `
    -Body (@{
        instagram_account_id = 1
        name = "AI Support Bot"
        automation_type = "ai_chatbot"
        trigger_keywords = ["help", "question", "?"]
        ai_prompt_id = 1  # ID from AI Prompt created earlier
    } | ConvertTo-Json)
```

## Troubleshooting Tests

### Issue: Database Connection Error
```powershell
# Check PostgreSQL is running
pg_isready -U postgres

# Check DATABASE_URL in .env
```

### Issue: Redis Connection Error
```powershell
# Check Redis is running
redis-cli ping

# Check REDIS_URL in .env
```

### Issue: ngrok Not Reachable
```powershell
# Restart ngrok
ngrok http 8000 --host-header="localhost:8000"

# Or use different subdomain
ngrok http 8000 --subdomain=my-instagram-bot
```

### Issue: AI Not Responding
```powershell
# Check OPENCODE_ZEN_API_KEY is set
# Test OpenCode Zen connection directly
python -c "import asyncio; from backend.services.ai_service import ai_service; print(asyncio.run(ai_service.test_connection()))"
```

### Issue: Worker Not Processing Jobs
```powershell
# Check RQ worker is running
rq info

# Check for failed jobs
rq failed
```

## Performance Testing

### Load Test
```powershell
# Test multiple concurrent requests
1..10 | ForEach-Object {
    Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET
}
```

### Check Response Times
```powershell
Measure-Command {
    Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET
}
```