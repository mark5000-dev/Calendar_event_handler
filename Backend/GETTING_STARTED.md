# Backend Project Setup Complete ✅

Your FastAPI backend is fully scaffolded with $0 hosting infrastructure baked in. Here's what's been created:

## 📁 Project Structure

```
Backend/
├── app/
│   ├── core/                      # Configuration
│   │   ├── config.py              # Settings from environment
│   │   ├── constants.py           # Enums and defaults
│   │   ├── database.py            # SQLAlchemy + Neon setup
│   │   └── security.py            # JWT and password hashing
│   │
│   ├── models/                    # ORM Models
│   │   └── __init__.py            # User, Event, Reminder, Todo, MealPlan, Favorite
│   │
│   ├── schemas/                   # Pydantic validators
│   │   └── __init__.py            # Request/response DTOs
│   │
│   ├── api/
│   │   ├── dependencies.py        # FastAPI dependency injection
│   │   ├── routes/
│   │   │   ├── auth.py            # /api/auth (register/login)
│   │   │   ├── events.py          # /api/events (CRUD)
│   │   │   ├── todos.py           # /api/todos (CRUD)
│   │   │   └── meals.py           # /api/meals (CRUD)
│   │
│   ├── workers/
│   │   ├── scheduler.py           # ⭐ APScheduler - Reminder engine
│   │   └── tasks/                 # Extensible task modules
│   │
│   ├── notifications/
│   │   └── email_service.py       # SendGrid integration
│   │
│   └── main.py                    # FastAPI app factory with lifespan events
│
├── tests/                         # Unit tests (placeholder)
├── requirements.txt               # Python dependencies
├── run.py                         # Quick start script
├── Dockerfile                     # Container image
├── docker-compose.yml             # Local dev environment
├── fly.toml                       # Fly.io production config
├── .env.example                   # Environment template
├── .env.development               # Local dev vars
├── .env.production                # Production secrets template
├── .gitignore                     # Git ignore rules
│
├── README.md                      # Setup and usage guide
├── SCHEDULER_GUIDE.md             # Deep dive: APScheduler
└── DEPLOYMENT_GUIDE.md            # Neon + Fly.io deployment
```

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- Python 3.10+
- Neon PostgreSQL (free at https://neon.tech)

### Setup

```bash
cd Backend

# 1. Create Neon database
# - Go to https://neon.tech
# - Sign up (free)
# - Create PostgreSQL database
# - Copy connection string

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate (Windows)

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.development .env

# 5. Edit .env - replace DATABASE_URL with your Neon connection string
# Example: postgresql://user:password@ec2-xxx.amazonaws.com/dbname?sslmode=require

# 6. Run
python run.py

# Done! API available at: http://localhost:8000/docs
```

## 📚 File Guide

### Core System Files

| File | Purpose | Key Features |
|------|---------|---|
| [app/main.py](app/main.py) | App factory | Lifespan events, scheduler startup/shutdown |
| [app/core/config.py](app/core/config.py) | Settings | Environment variables, defaults, validators |
| [app/core/database.py](app/core/database.py) | Database | Async SQLAlchemy, connection pooling |
| [app/models/__init__.py](app/models/__init__.py) | ORM Models | 6 tables with relationships |
| [app/schemas/__init__.py](app/schemas/__init__.py) | Pydantic | Request/response validation |

### API Routes

| Route | Methods | Purpose |
|-------|---------|---------|
| [app/api/routes/auth.py](app/api/routes/auth.py) | POST | Register, login (JWT) |
| [app/api/routes/events.py](app/api/routes/events.py) | CRUD | Event management with reminders |
| [app/api/routes/todos.py](app/api/routes/todos.py) | CRUD | To-do list items |
| [app/api/routes/meals.py](app/api/routes/meals.py) | CRUD | Meal planning |

### Background Jobs ⭐ (Critical)

| File | Purpose | Key Feature |
|------|---------|---|
| [app/workers/scheduler.py](app/workers/scheduler.py) | Reminder engine | Runs every 5 min, sends emails |
| [app/notifications/email_service.py](app/notifications/email_service.py) | Email sending | SendGrid integration |

### Configuration & Deployment

| File | Purpose |
|------|---------|
| [.env.development](.env.development) | Local development vars |
| [.env.production](.env.production) | Production template |
| [requirements.txt](requirements.txt) | Python dependencies |
| [Dockerfile](Dockerfile) | Container image |
| [docker-compose.yml](docker-compose.yml) | Local dev orchestration |
| [fly.toml](fly.toml) | Fly.io production config |
| [README.md](README.md) | Full setup guide |
| [SCHEDULER_GUIDE.md](SCHEDULER_GUIDE.md) | APScheduler deep dive |
| [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | Neon + Fly.io steps |

## 🔑 Key Technologies

### Backend Framework
- **FastAPI** - Modern, async-first Python web framework
- **Uvicorn** - ASGI server (production-grade)

### Database
- **SQLAlchemy** - Async ORM (works great with PostgreSQL)
- **asyncpg** - Fast async PostgreSQL driver
- **Neon** - Serverless PostgreSQL (free tier: 10GB)

### Authentication
- **python-jose** - JWT token generation/validation
- **passlib + bcrypt** - Secure password hashing

### Background Jobs ⭐
- **APScheduler** - In-process job scheduler (no Celery needed!)
  - Runs every 5 minutes
  - Checks for pending reminders
  - Sends emails via SendGrid
  - Updates reminder status

### Email
- **SendGrid** - Email service (free tier: 100 emails/day)

### Infrastructure
- **Fly.io** - Backend deployment (free tier: 3 always-on machines)
- **Neon** - Database (free tier: 10GB PostgreSQL)
- **Docker** - Containerization

## 🔧 Configuration

### Environment Variables

Copy `.env.development` to `.env` for local development:

```bash
DATABASE_URL="postgresql://..."  # From Neon or local Postgres
SECRET_KEY="your-32-char-key"     # Min 32 characters
SENDGRID_API_KEY=""               # Leave empty for dev
ENVIRONMENT="development"
DEBUG="true"
SCHEDULER_ENABLED="true"          # Keep reminders enabled
REMINDER_CHECK_INTERVAL=5         # Minutes between checks
```

### Production Secrets (Fly.io)

Set via command line (NOT in files):
```bash
fly secrets set DATABASE_URL "postgresql://..."
fly secrets set SECRET_KEY "production-key-32-chars"
fly secrets set SENDGRID_API_KEY "SG.xxxxx"
```

## 📡 API Examples

### Register User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "john_doe",
    "password": "SecurePassword123!"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }'
# Returns: {"access_token": "eyJ0eXAi...", "token_type": "bearer"}
```

### Create Event with Reminders
```bash
curl -X POST http://localhost:8000/api/events \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "F1 Monaco Grand Prix",
    "event_type": "sports",
    "start_time": "2024-05-26T15:00:00Z",
    "end_time": "2024-05-26T17:00:00Z",
    "reminders": [
      {"minutes_before": 2880, "reminder_type": "email"},
      {"minutes_before": 30, "reminder_type": "email"}
    ]
  }'
```

### Get Events
```bash
curl -X GET http://localhost:8000/api/events \
  -H "Authorization: Bearer {token}"
```

## 🎯 Reminder System Explained

The heart of the app is the **APScheduler reminder engine**:

```
FastAPI starts
    ↓
APScheduler initializes
    ↓
Every 5 minutes:
    - Query: SELECT reminders WHERE status='pending' AND trigger_time <= now
    - For each reminder: Send email via SendGrid
    - Update reminder status to 'sent' or 'failed'
    ↓
Example flow:
    Event: F1 Race on May 26, 3:00 PM UTC
    Reminders: [2880 min before, 30 min before]
    
    May 24, 3:00 PM: First reminder triggers → Email sent
    May 26, 2:30 PM: Second reminder triggers → Email sent
    May 26, 3:00 PM: Event occurs
```

**Key advantage:** No external job queue needed! Runs directly in FastAPI.

See [SCHEDULER_GUIDE.md](SCHEDULER_GUIDE.md) for deep technical details.

## 📊 Database Schema

### Core Tables

```sql
users                -- User accounts
├── events          -- Calendar events
│   └── reminders   -- Event reminders
├── todo_items      -- To-do list
├── meal_plans      -- Meal planning
└── favorites       -- Favorite artists
```

### Key Features
- ✅ Async SQLAlchemy support
- ✅ Automatic timestamps (created_at, updated_at)
- ✅ Cascade deletes (delete user → delete their events)
- ✅ RRULE support for recurring events
- ✅ Indexes on frequently queried fields

## 🚢 Deployment ($0 MVP Cost)

### Fly.io Backend (Free Tier)
```bash
# 1. Install Fly CLI
curl -L https://fly.io/install.sh | sh

# 2. Login
fly auth login

# 3. Create app
fly apps create calendar-event-handler

# 4. Set secrets
fly secrets set DATABASE_URL "postgresql://..."
fly secrets set SECRET_KEY "your-key"
fly secrets set SENDGRID_API_KEY "SG.xxxxx"

# 5. Deploy
fly deploy

# 6. Keep always-on (for scheduler)
fly scale count 1

# View: calendar-event-handler.fly.dev
```

### Neon Database (Free Tier)
```bash
# 1. Sign up at neon.tech
# 2. Create PostgreSQL database
# 3. Get connection string
# 4. Set as DATABASE_URL environment variable
```

### Cost: $0/month
- Fly.io: $0 (free tier: 3 machines, always-on)
- Neon: $0 (free tier: 10GB database)
- SendGrid: $0 (free tier: 100 emails/day)

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed steps.

## 📖 Documentation

- **[README.md](README.md)** - Complete setup and usage guide
- **[SCHEDULER_GUIDE.md](SCHEDULER_GUIDE.md)** - APScheduler deep dive
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Neon + Fly.io deployment
- **Code comments** - Every file has detailed docstrings

## ✅ What's Implemented

- [x] FastAPI app with async support
- [x] SQLAlchemy ORM models (User, Event, Reminder, Todo, MealPlan, Favorite)
- [x] Pydantic request/response schemas
- [x] JWT authentication (register/login)
- [x] Event CRUD endpoints
- [x] To-do CRUD endpoints
- [x] Meal plan CRUD endpoints
- [x] APScheduler reminder engine
- [x] SendGrid email integration
- [x] Docker/Docker Compose setup
- [x] Fly.io production config
- [x] Environment configuration
- [x] Health check endpoint
- [x] CORS middleware
- [x] Error handling

## 📋 Next Steps

1. **Test locally:**
   ```bash
   docker-compose up
   # Visit http://localhost:8000/docs
   ```

2. **Set up database:**
   - Local: Docker Postgres (included in docker-compose)
   - Production: Sign up at neon.tech

3. **Configure email:**
   - Sign up at sendgrid.com
   - Add API key to .env

4. **Deploy to Fly.io:**
   - See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

5. **Frontend development:**
   - See [../Frontend/README.MD](../Frontend/README.MD)

6. **Advanced features (Future):**
   - [ ] Google Calendar integration
   - [ ] SMS reminders (Twilio)
   - [ ] Push notifications
   - [ ] Multi-user sharing
   - [ ] Advanced analytics

## 🆘 Troubleshooting

### App won't start
- Check Python version: `python --version` (need 3.10+)
- Check dependencies: `pip install -r requirements.txt`
- Check environment: `cat .env` (DATABASE_URL may be missing)

### Database connection error
- Local: Make sure Docker Postgres is running
- Production: Check DATABASE_URL in Fly secrets

### Scheduler not running
- Check logs: `docker-compose logs` or `fly logs`
- Verify: `SCHEDULER_ENABLED=true` in .env
- Verify: Backend is always-on (Fly: `fly scale count 1`)

### Reminders not sending
- Check SendGrid API key: `echo $SENDGRID_API_KEY`
- Check logs for email errors
- Verify sender email is verified in SendGrid

See [README.md](README.md) for more troubleshooting.

## 📞 Support

- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **APScheduler**: https://apscheduler.readthedocs.io/
- **Neon**: https://neon.tech/docs/
- **Fly.io**: https://fly.io/docs/

---

**Everything is ready to run!** Start with `docker-compose up` and visit http://localhost:8000/docs to explore the API.

Happy coding! 🎉
