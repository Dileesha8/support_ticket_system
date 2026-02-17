# Quick Start Guide

## Prerequisites
- Docker Desktop installed and running
- (Optional) Anthropic API key from https://console.anthropic.com/

## Step-by-Step Setup

### 1. Extract the Project
```bash
# Unzip the submitted file
unzip support-ticket-system.zip
cd support-ticket-system
```

### 2. Configure API Key (Optional)
The system works without an API key but will use default categorization.

**Option A: Using .env file**
```bash
# Edit the .env file
nano .env

# Add your API key:
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxx
```

**Option B: Using environment variable**
```bash
export ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxx
```

### 3. Start the Application
```bash
docker-compose up --build
```

**What happens:**
1. PostgreSQL database starts (port 5432)
2. Django backend builds and starts (port 8000)
   - Automatically runs migrations
   - Creates database tables
3. React frontend builds and starts (port 3000)
   - Connects to backend API

**Wait for these messages:**
```
ticket_backend  | Starting Django server...
ticket_backend  | Django version 4.2.7, using settings 'config.settings'
ticket_frontend | webpack compiled successfully
```

### 4. Access the Application

**Frontend (Main App):**
http://localhost:3000

**Backend API:**
http://localhost:8000/api/tickets/

**API Documentation:**
- GET http://localhost:8000/api/tickets/ - List tickets
- POST http://localhost:8000/api/tickets/ - Create ticket
- PATCH http://localhost:8000/api/tickets/1/ - Update ticket
- GET http://localhost:8000/api/tickets/stats/ - Statistics
- POST http://localhost:8000/api/tickets/classify/ - Classify

### 5. Test the Application

**Create a Ticket:**
1. Go to http://localhost:3000
2. Fill in title: "Cannot access my account"
3. Fill in description: "I've been trying to login but keep getting error 401"
4. Watch as AI suggests category and priority
5. Click "Submit Ticket"
6. See your ticket appear in the list below

**Filter Tickets:**
1. Use the dropdown filters to filter by category, priority, or status
2. Use the search box to find specific tickets
3. All filters can be combined

**Update Status:**
1. Find a ticket in the list
2. Use the status dropdown at the bottom
3. Change from "Open" to "In Progress" to "Resolved" to "Closed"

**View Statistics:**
1. The dashboard shows total tickets, open tickets, and average per day
2. See breakdown by priority and category
3. Stats auto-update when you create new tickets

## Troubleshooting

### Port Already in Use
If you see "port is already allocated":
```bash
# Stop any conflicting services
docker-compose down

# Or change ports in docker-compose.yml
# Edit the "ports" section for each service
```

### Cannot Connect to Backend
```bash
# Check if backend is running
docker ps

# Check backend logs
docker logs ticket_backend

# Restart services
docker-compose restart
```

### LLM Not Working
1. Check your API key is correct
2. Visit https://console.anthropic.com/ to verify
3. Check backend logs: `docker logs ticket_backend`
4. System works without API key (uses defaults)

### Frontend Not Loading
```bash
# Check frontend logs
docker logs ticket_frontend

# Rebuild frontend
docker-compose up --build frontend
```

### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up --build

# This deletes all data and starts fresh
```

## Stopping the Application

```bash
# Stop services (data preserved)
docker-compose down

# Stop and remove all data
docker-compose down -v
```

## Development Mode

To make code changes and see them live:

**Backend:**
```bash
# Edit files in backend/
# Django auto-reloads on file changes
```

**Frontend:**
```bash
# Edit files in frontend/src/
# React hot-reloads automatically
```

## Testing Without Docker

If you want to run locally without Docker:

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

**Frontend:**
```bash
cd frontend
npm install
npm start
```

**Database:**
- Install PostgreSQL locally
- Create database: `ticketdb`
- Update backend/config/settings.py with local DB credentials

## Next Steps

1. ✅ Create some sample tickets
2. ✅ Test the filtering and search
3. ✅ Try the AI classification
4. ✅ Update ticket statuses
5. ✅ View the statistics dashboard

## Support

For issues:
1. Check the logs: `docker logs <container_name>`
2. Review the README.md for detailed documentation
3. Ensure Docker has enough resources (4GB RAM minimum)

## Architecture Overview

```
┌─────────────┐
│   Browser   │
│ (React App) │
└──────┬──────┘
       │ HTTP
       ↓
┌─────────────┐     ┌──────────────┐
│   Django    │────→│  PostgreSQL  │
│   Backend   │     │   Database   │
└──────┬──────┘     └──────────────┘
       │
       ↓
┌─────────────┐
│  Anthropic  │
│  Claude API │
└─────────────┘
```

All services run in Docker containers and communicate over a Docker network.

---

**Ready to go! Visit http://localhost:3000 to start using the app.**
