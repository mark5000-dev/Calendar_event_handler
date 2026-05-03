# Backend Setup Checklist & Quick Reference

## ✅ Project Setup Verification

### Directory Structure
- [x] `Backend/app/` - Main application package
- [x] `Backend/app/core/` - Configuration, database, security
- [x] `Backend/app/models/` - ORM models
- [x] `Backend/app/schemas/` - Pydantic validators
- [x] `Backend/app/api/` - Routes and dependencies
- [x] `Backend/app/workers/` - APScheduler
- [x] `Backend/app/notifications/` - Email service
- [x] `Backend/tests/` - Test directory
- [x] Docker & deployment configs
- [x] Documentation files

### Core Files Created
- [x] `app/main.py` - FastAPI app factory
- [x] `app/core/config.py` - Settings management
- [x] `app/core/database.py` - SQLAlchemy setup
- [x] `app/core/security.py` - JWT & password hashing
- [x] `app/core/constants.py` - Enums and defaults
- [x] `app/models/__init__.py` - ORM models
- [x] `app/schemas/__init__.py` - Request/response schemas
- [x] `app/api/dependencies.py` - FastAPI dependency injection
- [x] `app/api/routes/auth.py` - Authentication endpoints
- [x] `app/api/routes/events.py` - Event CRUD
- [x] `app/api/routes/todos.py` - To-do CRUD
- [x] `app/api/routes/meals.py` - Meal plan CRUD
- [x] `app/workers/scheduler.py` - APScheduler engine
- [x] `app/notifications/email_service.py` - SendGrid integration

### Configuration Files
- [x] `.env.example` - Template with all variables
- [x] `.env.development` - Local development settings
- [x] `.env.production` - Production template
- [x] `requirements.txt` - Python dependencies
- [x] `Dockerfile` - Container image definition
- [x] `docker-compose.yml` - Local dev orchestration
- [x] `fly.toml` - Fly.io production config
- [x] `.gitignore` - Git ignore rules
- [x] `run.py` - Quick start script

### Documentation
- [x] `README.md` - Comprehensive setup guide
- [x] `SCHEDULER_GUIDE.md` - APScheduler deep dive
- [x] `DEPLOYMENT_GUIDE.md` - Neon + Fly.io steps
- [x] `GETTING_STARTED.md` - Quick start guide

---

## 🚀 Quick Start Commands

### Development with Docker
```bash
cd Backend
docker-compose up
# Wait for containers to start
# Access: http://localhost:8000/docs
```

### Development with Python (Manual)
```bash
cd Backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate
pip install -r requirements.txt
cp .env.development .env
python run.py
# Access: http://localhost:8000/docs
```

### Production Deployment (Fly.io)
```bash
# 1. Install Fly CLI
curl -L https://fly.io/install.sh | sh

# 2. Login
fly auth login

# 3. Create app
fly apps create calendar-event-handler

# 4. Set secrets
fly secrets set DATABASE_URL "postgresql://..."
fly secrets set SECRET_KEY "your-32-char-key"
fly secrets set SENDGRID_API_KEY "SG.xxxxx"

# 5. Deploy
fly deploy

# 6. Keep always-on
fly scale count 1
```

---

## 📦 Technology Stack Summary

| Component | Technology | Free Tier |
|-----------|-----------|-----------|
| Backend | FastAPI + Python | ✅ |
| Database | PostgreSQL (Neon) | ✅ 10GB |
| ORM | SQLAlchemy | ✅ |
| Scheduling | APScheduler | ✅ |
| Email | SendGrid | ✅ 100/day |
| Auth | JWT (python-jose) | ✅ |
| Deployment | Fly.io | ✅ 3 machines |
| Container | Docker | ✅ |
| **Total Cost** | | **$0/month** |

---

## 🔌 API Endpoints Overview

### Authentication
```
POST   /api/auth/register     # Create account
POST   /api/auth/login        # Get JWT token
```

### Events
```
POST   /api/events            # Create event
GET    /api/events            # List all events
GET    /api/events/{id}       # Get specific event
PUT    /api/events/{id}       # Update event
DELETE /api/events/{id}       # Delete event
```

### To-Dos
```
POST   /api/todos             # Create to-do
GET    /api/todos             # List to-dos
GET    /api/todos/{id}        # Get specific to-do
PUT    /api/todos/{id}        # Update to-do
DELETE /api/todos/{id}        # Delete to-do
```

### Meals
```
POST   /api/meals             # Create meal
GET    /api/meals             # List meals
GET    /api/meals/{id}        # Get specific meal
PUT    /api/meals/{id}        # Update meal
DELETE /api/meals/{id}        # Delete meal
```

### System
```
GET    /health                # Health check
GET    /                      # App info
GET    /docs                  # Swagger UI (dev only)
GET    /redoc                 # ReDoc (dev only)
```

---

## 🔐 Security Features

- [x] JWT token-based authentication
- [x] Bcrypt password hashing
- [x] HTTPS ready (Fly.io/Vercel)
- [x] CORS middleware configured
- [x] Environment variable secrets
- [x] SQL injection prevention (SQLAlchemy ORM)
- [x] Request validation (Pydantic)
- [x] Role-based access (user_id check)

---

## 📊 Database Tables

### Users
```
id (UUID)
email (unique)
username (unique)
hashed_password
is_active
created_at, updated_at
```

### Events
```
id (UUID)
user_id (FK → users)
title, description
event_type (sports, tv_show, movie, concert, comedy, custom)
start_time, end_time
rrule (recurrence rule)
status (scheduled, completed, cancelled)
is_favorite
external_source, external_id
created_at, updated_at
└─ Reminders (one-to-many)
```

### Reminders
```
id (UUID)
event_id (FK → events)
minutes_before
status (pending, sent, failed, skipped)
reminder_type (email)
sent_at
error_message
created_at, updated_at
```

### Todo Items
```
id (UUID)
user_id (FK → users)
title, description
priority (low, medium, high)
status (pending, completed, cancelled)
due_date
completed_at
created_at, updated_at
```

### Meal Plans
```
id (UUID)
user_id (FK → users)
meal_date
meal_type (breakfast, lunch, dinner)
meal_name, description
ingredients, notes
created_at, updated_at
```

### Favorites
```
id (UUID)
user_id (FK → users)
favorite_type (artist, band, comedian, etc.)
name
external_id, external_source
auto_add_events
created_at, updated_at
```

---

## ⏰ APScheduler Reminder Flow

```
App starts
    ↓
APScheduler initializes in main.py lifespan
    ↓
Job registered: check_and_process_reminders
    ↓
Every 5 minutes (configurable):
    │
    ├─ Get current UTC time
    ├─ Query pending reminders where trigger_time <= now
    ├─ For each reminder:
    │  ├─ Get event and user details
    │  ├─ Send email via SendGrid
    │  ├─ Update reminder status (sent/failed)
    │  └─ Log result
    └─ Commit database transaction

Example Flow:
Event: F1 Monaco (May 26, 3:00 PM UTC)
Reminders: [2880 min before, 30 min before]

May 24, 3:00 PM UTC:
├─ Scheduler runs
├─ Finds reminder #1 (triggered)
├─ Sends email to user@example.com
└─ Sets status=sent

May 26, 2:30 PM UTC:
├─ Scheduler runs
├─ Finds reminder #2 (triggered)
├─ Sends email to user@example.com
└─ Sets status=sent
```

---

## 🔧 Environment Variables Explained

### Core Settings
```
APP_NAME              # Application name
ENVIRONMENT           # development | staging | production
DEBUG                 # true | false (enables docs, logging)
PORT                  # Server port (default: 8000)
```

### Database (Neon)
```
DATABASE_URL          # postgresql://user:pass@host/db?sslmode=require
DB_ECHO               # Log SQL queries (auto-set from DEBUG)
DB_POOL_SIZE          # Connection pool size (default: 5)
DB_POOL_RECYCLE       # Recycle conn after (seconds, default: 3600)
```

### Security
```
SECRET_KEY            # JWT signing key (min 32 chars for production)
ALGORITHM             # JWT algorithm (default: HS256)
ACCESS_TOKEN_EXPIRE_MINUTES  # Token validity (default: 43200 = 30 days)
```

### Email (SendGrid)
```
SENDGRID_API_KEY      # SendGrid API key (SG.xxxxx)
SENDGRID_FROM_EMAIL   # Sender email address
```

### Scheduler
```
SCHEDULER_ENABLED     # true | false (enable reminder system)
SCHEDULER_TIMEZONE    # Timezone for scheduler (default: UTC)
REMINDER_CHECK_INTERVAL  # Minutes between checks (default: 5)
DEFAULT_SPORT_REMINDERS  # Default reminders for sports events
DEFAULT_CUSTOM_REMINDERS # Default reminders for custom events
```

### Frontend
```
ALLOWED_ORIGINS       # CORS allowed origins
FRONTEND_URL          # Frontend application URL
```

---

## 🧪 Testing the API

### Using Swagger UI
1. Start the backend: `docker-compose up`
2. Visit: http://localhost:8000/docs
3. Click "Try it out" on any endpoint
4. Enter data and execute

### Using cURL

#### Register
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "SecurePassword123"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePassword123"
  }'
# Returns: {"access_token": "eyJ0eXAi...", "token_type": "bearer"}
```

#### Create Event (use token from login)
```bash
curl -X POST http://localhost:8000/api/events \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "F1 Monaco",
    "event_type": "sports",
    "start_time": "2024-05-26T15:00:00Z",
    "end_time": "2024-05-26T17:00:00Z"
  }'
```

#### List Events
```bash
curl -X GET http://localhost:8000/api/events \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 📈 Performance Targets (MVP)

- **Requests/sec**: ~100+ (single Fly.io machine)
- **Database connections**: 5 (default pool)
- **Email sending**: Non-blocking via SendGrid
- **Reminder checking**: Every 5 minutes, handles 1000+ records
- **Memory usage**: ~100-200MB
- **Startup time**: <2 seconds
- **Health check**: <10ms

---

## 🐛 Common Issues & Solutions

### Issue: Port 8000 already in use
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 8001
```

### Issue: Database connection failed
```bash
# Check if Docker Postgres is running
docker-compose ps

# Or use environment variable
DATABASE_URL="postgresql://user:pass@localhost:5432/calendar_dev"
```

### Issue: SendGrid emails not sending
```bash
# Check API key
echo $SENDGRID_API_KEY

# Verify sender email verified in SendGrid
# Check logs: docker-compose logs

# Check app status
curl http://localhost:8000/health
```

### Issue: APScheduler not running
```bash
# Verify it's enabled
grep SCHEDULER_ENABLED .env

# Check logs
docker-compose logs backend

# Ensure always-on in production
fly scale count 1
```

---

## 📚 Key Files to Understand First

1. **[app/main.py](app/main.py)** - Entry point, lifespan, routing
2. **[app/workers/scheduler.py](app/workers/scheduler.py)** - ⭐ Reminder engine
3. **[app/core/database.py](app/core/database.py)** - Database setup
4. **[app/models/__init__.py](app/models/__init__.py)** - Data models
5. **[app/api/routes/auth.py](app/api/routes/auth.py)** - Authentication

---

## 🎯 Next Development Steps

1. **Test locally** with `docker-compose up`
2. **Explore API** at http://localhost:8000/docs
3. **Create events** and verify reminders send
4. **Configure SendGrid** with real API key
5. **Set up Neon database** for production
6. **Deploy to Fly.io** using deployment guide
7. **Build frontend** (React, see Frontend/README.MD)
8. **Add features**:
   - [ ] Google Calendar sync
   - [ ] SMS reminders
   - [ ] Push notifications
   - [ ] Advanced filtering
   - [ ] Analytics dashboard

---

## 💰 Cost Monitoring

### Free Tier Limits
- **Fly.io**: 3 shared-cpu machines, always-on, unlimited data
- **Neon**: 10GB storage, unlimited connections
- **SendGrid**: 100 emails/day
- **GitHub Actions**: 2000 minutes/month

### When to Upgrade
- **1-10 users**: Stay on free tier indefinitely
- **100+ users**: Consider upgrade
  - Fly.io: +$5/month (dedicated CPU)
  - Neon: +$15/month (more storage)
  - SendGrid: +$5/month (if >100 emails/day)

---

## 📞 Support Resources

- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLAlchemy Async**: https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html
- **APScheduler**: https://apscheduler.readthedocs.io/
- **Neon**: https://neon.tech/docs/
- **Fly.io**: https://fly.io/docs/
- **SendGrid**: https://docs.sendgrid.com/

---

**Ready to go!** Start with `docker-compose up` and visit http://localhost:8000/docs 🚀
