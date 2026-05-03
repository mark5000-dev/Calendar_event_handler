# Calendar Event Handler - Backend Setup Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.10+
- Neon PostgreSQL account (free at https://neon.tech)
- Git

### Local Development Setup

1. **Create Neon database (free):**
   - Sign up at https://neon.tech
   - Create a PostgreSQL database
   - Copy connection string from dashboard

2. **Clone and enter backend directory:**
```bash
cd Backend
```

3. **Create virtual environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt
```

5. **Set up environment variables:**
```bash
# Copy the development template
cp .env.development .env

# Edit .env with your Neon connection string
# Find DATABASE_URL in .env and replace with your Neon connection string
# Example: postgresql://neon_user:password@ec2-xxx.compute.amazonaws.com:5432/calendar_dev?sslmode=require
```

6. **Run the app:**
```bash
python run.py
```

The API will be available at `http://localhost:8000`

## Architecture Overview

### Project Structure
```
Backend/
├── app/
│   ├── core/                 # Configuration and core utilities
│   │   ├── config.py         # Settings from environment
│   │   ├── constants.py      # Enums and defaults
│   │   ├── database.py       # SQLAlchemy setup
│   │   └── security.py       # JWT and password hashing
│   ├── models/               # SQLAlchemy ORM models
│   ├── schemas/              # Pydantic request/response models
│   ├── services/             # Business logic (placeholder)
│   ├── repositories/         # Database access layer
│   ├── api/
│   │   ├── routes/           # API endpoints
│   │   │   ├── auth.py       # Login/register
│   │   │   ├── events.py     # Event CRUD
│   │   │   ├── todos.py      # To-do CRUD
│   │   │   └── meals.py      # Meal plan CRUD
│   │   └── dependencies.py   # FastAPI dependency injection
│   ├── workers/              # Background jobs
│   │   ├── scheduler.py      # APScheduler configuration
│   │   └── tasks/            # Async tasks
│   ├── notifications/        # Email service
│   └── main.py               # FastAPI app factory
├── tests/                    # Unit tests
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container image
├── docker-compose.yml        # Local dev container orchestration
├── fly.toml                  # Fly.io production config
└── .env.example              # Environment template
```

## Key Components

### 1. **APScheduler - Reminder System** 🔔

The reminder system is the heart of the application. It runs **in-process** with FastAPI (no separate Celery needed for MVP).

**How it works:**
```python
# app/workers/scheduler.py
- Initializes when FastAPI starts
- Adds a job: "check_and_process_reminders" runs every 5 minutes
- Queries database for pending reminders where trigger_time <= now
- Sends emails via SendGrid
- Marks reminders as sent/failed
```

**Example flow:**
```
Event: F1 Race on May 15, 2:00 PM UTC
Reminders: [2880 min before, 30 min before]

May 13, 2:00 PM UTC: First reminder triggers → Email sent
May 15, 1:30 PM UTC: Second reminder triggers → Email sent
```

**Key files:**
- [app/workers/scheduler.py](app/workers/scheduler.py) - Main scheduler
- [app/notifications/email_service.py](app/notifications/email_service.py) - SendGrid integration

### 2. **Database - Neon PostgreSQL**

Uses async SQLAlchemy with PostgreSQL via Neon (free serverless database).

**Setup for production:**
1. Sign up at https://neon.tech
2. Create a PostgreSQL database
3. Get connection string: `postgresql://user:pass@host/dbname`
4. Set as `DATABASE_URL` environment variable

**Key tables:**
- `users` - User accounts
- `events` - Calendar events with RRULE support
- `reminders` - Event reminders
- `todo_items` - To-do list items
- `meal_plans` - Meal planning entries
- `favorites` - Favorite artists (for auto-reminders)

### 3. **Authentication - JWT**

Stateless JWT authentication using `python-jose`.

**Flow:**
```
POST /api/auth/register → User created
POST /api/auth/login → JWT token returned
GET /api/events → Include "Authorization: Bearer {token}"
```

**Token structure:**
```json
{
  "sub": "user-id",
  "exp": 1735689600,
  "iat": 1703153600
}
```

### 4. **Email Service - SendGrid**

Sends reminder emails via SendGrid free tier (100 emails/day).

**Setup:**
1. Sign up at https://sendgrid.com
2. Create API key
3. Verify sender email
4. Set `SENDGRID_API_KEY` environment variable

**Email templates:**
- Reminder email - 2 days & 30 min before events
- Welcome email - Sent on registration

## Environment Configuration

### Development (.env.development)
```bash
DATABASE_URL="postgresql://postgres:password@localhost:5432/calendar_dev"
ENVIRONMENT="development"
DEBUG="true"
SECRET_KEY="dev-key"
SCHEDULER_ENABLED="true"
```

### Production (Fly.io secrets)
```bash
# Set via Fly.io secrets (NOT in fly.toml)
fly secrets set DATABASE_URL="postgresql://..."
fly secrets set SECRET_KEY="production-key-32-chars-min"
fly secrets set SENDGRID_API_KEY="SG...."
```

## Deployment to Fly.io (Free Tier)

### One-time setup:
```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login to Fly.io
fly auth login

# Create app
fly apps create calendar-event-handler

# Create Postgres (via Neon - free)
# Set DATABASE_URL in fly.toml under [env]
```

### Deploy:
```bash
# Set secrets
fly secrets set SENDGRID_API_KEY="your-key"
fly secrets set SECRET_KEY="your-production-key"

# Deploy
fly deploy
```

### Monitor:
```bash
fly logs        # View logs
fly status      # Check app status
fly scale count 1  # Keep 1 instance always running
```

## API Endpoints

### Authentication
```
POST   /api/auth/register     # Create user account
POST   /api/auth/login        # Get JWT token
```

### Events
```
POST   /api/events            # Create event
GET    /api/events            # List user's events
GET    /api/events/{id}       # Get event details
PUT    /api/events/{id}       # Update event
DELETE /api/events/{id}       # Delete event
```

### To-Do Items
```
POST   /api/todos             # Create to-do
GET    /api/todos             # List to-dos
GET    /api/todos/{id}        # Get to-do
PUT    /api/todos/{id}        # Update to-do
DELETE /api/todos/{id}        # Delete to-do
```

### Meal Plans
```
POST   /api/meals             # Create meal plan
GET    /api/meals             # List meal plans
GET    /api/meals/{id}        # Get meal plan
PUT    /api/meals/{id}        # Update meal plan
DELETE /api/meals/{id}        # Delete meal plan
```

### Health
```
GET    /health                # Health check
GET    /                      # Root info
```

## Development Workflow

### Running the backend:

```bash
# 1. Activate virtual environment
source venv/bin/activate  # or: venv\Scripts\activate (Windows)

# 2. Run FastAPI
python run.py

# API available at http://localhost:8000
```

**Local Database Setup:**
- Uses Neon PostgreSQL (cloud database)
- No local database needed
- Development and production use same database (safe for MVP)
- Connection string in `.env` file

### Interactive Testing:
```bash
# Swagger UI
http://localhost:8000/docs

# ReDoc
http://localhost:8000/redoc
```

### Making API calls:
```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "securepassword123"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepassword123"
  }'

# Use token to get events
curl -X GET http://localhost:8000/api/events \
  -H "Authorization: Bearer {token}"
```

## Troubleshooting

### Database Connection Error
```
Error: could not connect to server
```
- Ensure PostgreSQL is running (check Docker)
- Verify DATABASE_URL in .env
- Check Neon connection string format

### Scheduler not running
```
Scheduler disabled or not initialized
```
- Ensure `SCHEDULER_ENABLED=true` in .env
- Check app startup logs: `fly logs`
- Scheduler only works if backend is always running

### SendGrid email not sending
```
Failed to send email
```
- Verify SENDGRID_API_KEY is set
- Check API key validity in SendGrid dashboard
- Verify sender email is verified
- Check Fly.io logs for detailed errors

### Port already in use
```
Address already in use
```
- Kill process on port 8000: `lsof -ti:8000 | xargs kill -9`
- Or use different port: `uvicorn app.main:app --port 8001`

## Performance Notes

### Reminder Checking
- Runs every 5 minutes (configurable via REMINDER_CHECK_INTERVAL)
- Efficient SQL query with indexed timestamps
- Handles up to thousands of pending reminders

### Database
- Connection pooling (5 connections by default)
- Connection recycling every 1 hour
- Indexes on: `user_id`, `start_time`, `reminder_status`

### Email Sending
- Async via SendGrid (non-blocking)
- Failed reminders logged but don't crash the system
- Retry logic built into APScheduler

## Cost Breakdown (MVP Phase)

| Component | Service | Cost | Details |
|-----------|---------|------|---------|
| Backend | Fly.io | $0 | 3 shared CPU machines always-on |
| Database | Neon | $0 | 10GB free tier |
| Email | SendGrid | $0 | 100 emails/day free |
| **TOTAL** | | **$0/month** | No credit card required |

## Next Steps

1. **Frontend Development**: See [Frontend README](../Frontend/README.MD)
2. **Database Migrations**: Use Alembic when ready for versioning
3. **Testing**: Create unit tests in [tests/](tests/)
4. **Monitoring**: Add Sentry/DataDog for production monitoring
5. **Advanced Features**:
   - Google Calendar integration
   - SMS reminders (Twilio)
   - Push notifications
   - Multi-user sharing

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [APScheduler Guide](https://apscheduler.readthedocs.io/)
- [Neon Docs](https://neon.tech/docs/)
- [SendGrid API](https://docs.sendgrid.com/)
- [Fly.io Deployment](https://fly.io/docs/)

---

**Questions?** Check the code comments or create an issue in the repository.
