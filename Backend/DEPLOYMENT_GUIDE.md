"""
Neon + Fly.io deployment setup guide.
"""

# NEON POSTGRESQL SETUP (Database)
# ==============================================================================

# 1. Sign up at https://neon.tech
#    - Free tier: 10GB storage, unlimited connections
#    - Serverless: auto-scales, auto-pauses when idle

# 2. Create PostgreSQL database
#    - Project name: calendar-event-handler
#    - Region: nearest to deployment region (e.g., US East if using Fly East)
#    - Branch: main

# 3. Get connection string
#    Dashboard → Connection String → "Connection string" tab
#    Format: postgresql://user:password@host/dbname?sslmode=require
#    
#    Example: postgresql://neon_user:xyz123@ec2-1-2-3-4.compute.amazonaws.com:5432/calendar_dev?sslmode=require

# 4. Set in environment
#    - Local: Copy to .env
#    - Fly.io: fly secrets set DATABASE_URL="..."

# DATABASE NOTES
# ==============================================================================
# - Neon provides serverless PostgreSQL (works great with async SQLAlchemy)
# - Connection pooling built-in
# - SSL required (sslmode=require in connection string)
# - 3-year retention for data (~6,000 records = 3MB, well under 10GB limit)
# - Scales seamlessly when needed

# FLY.IO DEPLOYMENT SETUP
# ==============================================================================

# PREREQUISITE: Install Fly CLI
# macOS/Linux:   curl -L https://fly.io/install.sh | sh
# Windows:       iwr https://fly.io/install.ps1 -useb | iex
# Verify:        fly version

# STEP 1: Login to Fly.io
# Command: fly auth login
# Creates account if needed (free tier available)
# No credit card required for free tier

# STEP 2: Create app
# Command: fly apps create calendar-event-handler
# This registers your app on Fly.io infrastructure

# STEP 3: Configure environment secrets
# Command: fly secrets set VAR_NAME "value"
# 
# Required secrets:
fly secrets set DATABASE_URL "postgresql://..." # From Neon
fly secrets set SECRET_KEY "your-secret-key-min-32-chars"
fly secrets set SENDGRID_API_KEY "SG.xxxxx"

# Verify secrets set:
# fly secrets list

# STEP 4: Deploy
# Command: fly deploy
# - Reads fly.toml configuration
# - Builds Docker image
# - Deploys to Fly infrastructure
# - Takes ~2-3 minutes first time

# STEP 5: Scale to always-on
# By default, Fly spins down machines after 15 minutes idle
# For scheduler to work 24/7, must be always-on:
#
# Command: fly scale count 1
# This ensures 1 machine is always running
#
# Cost: Still FREE on free tier (3 shared-cpu instances, 256MB RAM each)

# STEP 6: Test deployment
# Command: fly open
# Should show: {"message": "Welcome to Calendar Event Handler"}
#
# Logs: fly logs
# Status: fly status
# SSH: fly ssh console

# FLY.IO FREE TIER LIMITS
# ==============================================================================
# ✅ 3 shared-cpu-1x 256MB machines (always-on per month)
# ✅ 160 GB outbound data transfer/month
# ✅ 3 GB persistent volume storage
# ✅ 160 hours total compute/month (unlimited for 3 machines)
# ❌ Custom domains: upgrade to paid ($5/month)
# ✅ Default domain: calendar-event-handler.fly.dev

# Perfect for MVP. Costs when you scale to multiple users/regions.

# EXAMPLE FLY.IO DEPLOYMENT WORKFLOW
# ==============================================================================

# 1. Install Fly CLI
#    curl -L https://fly.io/install.sh | sh

# 2. Login
#    fly auth login

# 3. Create Neon database
#    - Go to neon.tech, sign up
#    - Create PostgreSQL instance
#    - Copy connection string

# 4. Create Fly app
#    fly apps create calendar-event-handler

# 5. Set secrets
#    fly secrets set DATABASE_URL "postgresql://..."
#    fly secrets set SECRET_KEY "your-32-char-secret-key"
#    fly secrets set SENDGRID_API_KEY "SG.xxxxx"

# 6. Deploy
#    fly deploy

# 7. Check status
#    fly status
#    fly logs

# 8. Scale to always-on
#    fly scale count 1

# 9. Test
#    fly open
#    curl https://calendar-event-handler.fly.dev/health

# MONITORING
# ==============================================================================

# View logs:
#   fly logs
#   fly logs --tail=100  # Last 100 lines

# SSH into machine:
#   fly ssh console

# View metrics:
#   fly metrics

# List machines:
#   fly machine list

# Check app status:
#   fly status

# TROUBLESHOOTING
# ==============================================================================

# Scheduler not running?
#   - Check: fly logs | grep "Scheduler"
#   - Ensure: SCHEDULER_ENABLED=true in fly.toml
#   - Verify: auto_stop_machines = false in fly.toml
#   - Check: fly scale count 1

# Database connection error?
#   - Verify: DATABASE_URL is set (fly secrets list)
#   - Check: Neon database is online
#   - Test: fly ssh console → psql $DATABASE_URL

# Email not sending?
#   - Verify: SENDGRID_API_KEY is set
#   - Check: Key is valid in SendGrid dashboard
#   - Test: Manual email send via SendGrid UI

# Out of memory?
#   - Upgrade machine: fly machine update <id> --memory 512
#   - Or scale to more instances: fly scale count 2

# ROLLBACK
# ==============================================================================

# Revert to previous deployment:
#   fly deploy --image-ref $(fly image show)
#   
# Or list all releases:
#   fly releases
#   fly deploy --image-ref <image-id>

# SCALING UP (WHEN NEEDED)
# ==============================================================================

# Add more machines:
#   fly scale count 2  # 2 machines handling load

# Increase memory:
#   fly machine update <id> --memory 512

# Switch to paid tier for custom domain:
#   fly billing account add-payment-method
#   fly organizations create <org-name>

# Add managed PostgreSQL (if outgrowing Neon):
#   fly postgres create
#   fly postgres admin <db-id>

# COST ESTIMATION
# ==============================================================================

# Current (MVP):
#  - Backend: $0 (free tier)
#  - Database: $0 (Neon free)
#  - Email: $0 (SendGrid free 100/day)
#  - Total: $0/month

# When you scale (100+ users):
#  - Backend: $5/month (2 shared-cpu machines)
#  - Database: $15/month (more storage, higher limits)
#  - Email: $5/month (if exceeding SendGrid free tier)
#  - Total: ~$25/month

# At scale (1000+ users):
#  - Backend: $50/month (dedicated CPU)
#  - Database: $50/month (managed PostgreSQL)
#  - Email: $30/month (higher volume)
#  - Total: ~$130/month

# REFERENCES
# ==============================================================================
# Fly.io Docs:     https://fly.io/docs/
# Neon Docs:       https://neon.tech/docs/
# FastAPI Deploy:  https://fastapi.tiangolo.com/deployment/
# Docker Guide:    https://docs.docker.com/get-started/
