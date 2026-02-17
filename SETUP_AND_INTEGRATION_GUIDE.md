# Complete Folder Setup and Integration Guide

This guide walks through the entire project setup process from scratch, explaining how each component integrates with the others.

## 📁 Project Structure Overview

```
support-ticket-system/
├── backend/                    # Django backend application
│   ├── config/                # Django project configuration
│   │   ├── __init__.py
│   │   ├── settings.py       # Main settings (DB, CORS, API keys)
│   │   ├── urls.py           # Root URL routing
│   │   └── wsgi.py           # WSGI application
│   ├── tickets/              # Main Django app
│   │   ├── __init__.py
│   │   ├── admin.py          # Django admin configuration
│   │   ├── apps.py           # App configuration
│   │   ├── models.py         # Ticket data model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # API views and endpoints
│   │   ├── urls.py           # App URL routing
│   │   └── llm_service.py    # Claude API integration
│   ├── Dockerfile            # Backend container definition
│   ├── .dockerignore         # Files to exclude from build
│   ├── requirements.txt      # Python dependencies
│   ├── manage.py             # Django management script
│   └── entrypoint.sh         # Startup script (migrations)
├── frontend/                  # React frontend application
│   ├── public/               # Static files
│   │   └── index.html        # HTML entry point
│   ├── src/                  # React source code
│   │   ├── components/       # React components
│   │   │   ├── TicketForm.js    # Create ticket form
│   │   │   ├── TicketList.js    # List/filter tickets
│   │   │   └── Dashboard.js     # Statistics display
│   │   ├── App.js            # Main application component
│   │   ├── api.js            # Backend API client
│   │   ├── index.js          # React entry point
│   │   └── index.css         # Global styles
│   ├── Dockerfile            # Frontend container definition
│   ├── .dockerignore         # Files to exclude from build
│   └── package.json          # Node.js dependencies
├── docker-compose.yml        # Multi-container orchestration
├── .env                      # Environment variables (API keys)
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation
```

## 🔧 Step-by-Step Setup Process

### Phase 1: Initial Project Structure

#### Step 1.1: Create Root Directory
```bash
mkdir support-ticket-system
cd support-ticket-system
git init
```

**Purpose**: Creates the project root and initializes version control

#### Step 1.2: Create Main Directories
```bash
mkdir backend frontend
```

**Purpose**: Separates backend and frontend concerns

### Phase 2: Backend Setup

#### Step 2.1: Backend Directory Structure
```bash
cd backend
mkdir config tickets
```

**Purpose**: 
- `config/` - Django project settings and configuration
- `tickets/` - Main application with business logic

#### Step 2.2: Django Configuration Files

**Create `config/settings.py`**
```python
# Key configurations:
INSTALLED_APPS = [
    # Django defaults
    'django.contrib.admin',
    'django.contrib.auth',
    # Third-party
    'rest_framework',      # For REST API
    'corsheaders',         # For frontend communication
    # Our app
    'tickets',             # Main application
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB'),
        'USER': os.environ.get('POSTGRES_USER'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD'),
        'HOST': os.environ.get('POSTGRES_HOST'),
        'PORT': '5432',
    }
}

# Allow frontend to make requests
CORS_ALLOW_ALL_ORIGINS = True
```

**Integration Point**: This connects Django to PostgreSQL and enables React frontend communication

**Create `config/urls.py`**
```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('tickets.urls')),  # Route all /api/ to tickets app
]
```

**Integration Point**: Routes all API requests to the tickets app

#### Step 2.3: Tickets App Files

**Create `tickets/models.py`**
```python
class Ticket(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(category__in=['billing', 'technical', 'account', 'general']),
                name='valid_category'
            ),
            # Similar for priority and status
        ]
```

**Integration Point**: Defines database schema with PostgreSQL constraints

**Create `tickets/serializers.py`**
```python
class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'title', 'description', 'category', 'priority', 'status', 'created_at']
```

**Integration Point**: Converts Python objects to JSON for frontend

**Create `tickets/llm_service.py`**
```python
from anthropic import Anthropic

class LLMClassifier:
    def __init__(self):
        self.api_key = settings.ANTHROPIC_API_KEY
        self.client = Anthropic(api_key=self.api_key)
    
    def classify_ticket(self, description: str) -> dict:
        # Call Claude API for classification
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            messages=[{"role": "user", "content": prompt}]
        )
        return parsed_classification
```

**Integration Point**: Connects to Anthropic API for AI classification

**Create `tickets/views.py`**
```python
class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    
    def get_queryset(self):
        # Handle filtering
        queryset = Ticket.objects.all().order_by('-created_at')
        if self.request.query_params.get('category'):
            queryset = queryset.filter(category=category)
        return queryset
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        # Database-level aggregation
        priority_counts = all_tickets.values('priority').annotate(
            count=Count('id')
        )
        return Response(stats_data)

@api_view(['POST'])
def classify_ticket(request):
    # Call LLM service
    classification = llm_classifier.classify_ticket(description)
    return Response(classification)
```

**Integration Point**: 
- Exposes REST API endpoints to frontend
- Uses LLM service for classification
- Queries PostgreSQL database

**Create `tickets/urls.py`**
```python
router = DefaultRouter()
router.register(r'tickets', TicketViewSet, basename='ticket')

urlpatterns = [
    path('', include(router.urls)),
    path('tickets/classify/', classify_ticket),
]
```

**Integration Point**: Maps URLs to views

#### Step 2.4: Backend Docker Setup

**Create `backend/Dockerfile`**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install PostgreSQL client for health checks
RUN apt-get update && apt-get install -y postgresql-client

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Make entrypoint executable
RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
```

**Integration Point**: Creates backend container with all dependencies

**Create `backend/entrypoint.sh`**
```bash
#!/bin/bash

# Wait for PostgreSQL to be ready
while ! pg_isready -h db -p 5432 -U postgres; do
  sleep 1
done

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver 0.0.0.0:8000
```

**Integration Point**: 
- Ensures database is ready before starting
- Automatically creates/updates database tables
- Starts Django development server

**Create `backend/requirements.txt`**
```
Django==4.2.7
djangorestframework==3.14.0
psycopg2-binary==2.9.9        # PostgreSQL adapter
django-cors-headers==4.3.1     # CORS support
anthropic==0.18.1              # Claude API client
```

**Integration Point**: Lists all Python dependencies needed

### Phase 3: Frontend Setup

#### Step 3.1: Frontend Directory Structure
```bash
cd frontend
mkdir -p src/components public
```

#### Step 3.2: React Configuration

**Create `frontend/package.json`**
```json
{
  "name": "support-ticket-frontend",
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "axios": "^1.6.2"          // For API calls
  },
  "proxy": "http://backend:8000"  // Routes API calls to backend
}
```

**Integration Point**: 
- Defines React dependencies
- Configures proxy to backend (enables API calls without CORS in development)

**Create `frontend/src/api.js`**
```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const ticketAPI = {
  getTickets: async (filters = {}) => {
    const params = new URLSearchParams(filters);
    const response = await api.get(`/tickets/?${params}`);
    return response.data;
  },
  
  createTicket: async (ticketData) => {
    const response = await api.post('/tickets/', ticketData);
    return response.data;
  },
  
  classifyTicket: async (description) => {
    const response = await api.post('/tickets/classify/', { description });
    return response.data;
  },
};
```

**Integration Point**: 
- Centralizes all backend API calls
- Handles HTTP requests to Django backend
- Provides clean interface for components

#### Step 3.3: React Components

**Create `frontend/src/components/TicketForm.js`**
```javascript
function TicketForm({ onTicketCreated }) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'general',
    priority: 'medium',
  });
  
  const handleDescriptionBlur = async () => {
    // Call backend for AI classification
    const classification = await ticketAPI.classifyTicket(formData.description);
    
    // Update form with AI suggestions
    setFormData(prev => ({
      ...prev,
      category: classification.suggested_category,
      priority: classification.suggested_priority,
    }));
  };
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Create ticket via API
    const newTicket = await ticketAPI.createTicket(formData);
    
    // Clear form and notify parent
    setFormData({ title: '', description: '', category: 'general', priority: 'medium' });
    onTicketCreated(newTicket);
  };
}
```

**Integration Point**: 
- Calls `/api/tickets/classify/` for AI suggestions
- Calls `/api/tickets/` to create tickets
- Notifies parent component on success

**Create `frontend/src/components/TicketList.js`**
```javascript
function TicketList({ refreshTrigger }) {
  const [tickets, setTickets] = useState([]);
  const [filters, setFilters] = useState({
    category: '',
    priority: '',
    status: '',
    search: '',
  });
  
  const fetchTickets = async () => {
    const data = await ticketAPI.getTickets(filters);
    setTickets(data);
  };
  
  useEffect(() => {
    fetchTickets();
  }, [filters, refreshTrigger]);  // Refetch when filters or trigger changes
  
  const handleStatusChange = async (ticketId, newStatus) => {
    await ticketAPI.updateTicket(ticketId, { status: newStatus });
    fetchTickets();  // Refresh list
  };
}
```

**Integration Point**: 
- Calls `/api/tickets/` with query parameters
- Calls `/api/tickets/<id>/` for updates
- Re-fetches when filters change or new ticket created

**Create `frontend/src/components/Dashboard.js`**
```javascript
function Dashboard({ refreshTrigger }) {
  const [stats, setStats] = useState(null);
  
  const fetchStats = async () => {
    const data = await ticketAPI.getStats();
    setStats(data);
  };
  
  useEffect(() => {
    fetchStats();
  }, [refreshTrigger]);  // Refresh when new ticket created
}
```

**Integration Point**: 
- Calls `/api/tickets/stats/` for aggregated data
- Auto-refreshes when tickets change

**Create `frontend/src/App.js`**
```javascript
function App() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  
  const handleTicketCreated = (newTicket) => {
    setRefreshTrigger(prev => prev + 1);  // Trigger refresh in child components
  };
  
  return (
    <div className="app">
      <TicketForm onTicketCreated={handleTicketCreated} />
      <Dashboard refreshTrigger={refreshTrigger} />
      <TicketList refreshTrigger={refreshTrigger} />
    </div>
  );
}
```

**Integration Point**: 
- Coordinates all components
- Manages refresh trigger for real-time updates

#### Step 3.4: Frontend Docker Setup

**Create `frontend/Dockerfile`**
```dockerfile
FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy application code
COPY . .

EXPOSE 3000

CMD ["npm", "start"]
```

**Integration Point**: Creates frontend container with Node.js and React

### Phase 4: Docker Compose Integration

#### Step 4.1: Create `docker-compose.yml`

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: ticketdb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5
  
  # Django Backend
  backend:
    build: ./backend
    volumes:
      - ./backend:/app
    ports:
      - "8000:8000"
    environment:
      - POSTGRES_HOST=db          # Connect to 'db' service
      - POSTGRES_DB=ticketdb
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}  # From .env file
    depends_on:
      db:
        condition: service_healthy  # Wait for db to be ready
  
  # React Frontend
  frontend:
    build: ./frontend
    volumes:
      - ./frontend:/app
      - /app/node_modules
    ports:
      - "3000:3000"
    depends_on:
      - backend                     # Wait for backend to start
    stdin_open: true
    tty: true

volumes:
  postgres_data:                    # Persist database data
```

**Integration Points**:

1. **Service Dependencies**:
   - Frontend depends on Backend
   - Backend depends on Database (with health check)
   - Services start in correct order

2. **Networking**:
   - All services on same Docker network
   - Backend can reach database via hostname `db`
   - Frontend can reach backend via hostname `backend`

3. **Environment Variables**:
   - Database credentials passed to backend
   - API key passed from `.env` file
   - All configurable without code changes

4. **Data Persistence**:
   - `postgres_data` volume persists database across restarts
   - Code volumes mount for hot-reload during development

5. **Health Checks**:
   - Database health check ensures it's ready before backend starts
   - Prevents connection errors during startup

### Phase 5: Environment Configuration

#### Step 5.1: Create `.env` File
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

**Integration Point**: Provides API key to backend container

#### Step 5.2: Create `.env.example`
```bash
ANTHROPIC_API_KEY=your_api_key_here
```

**Integration Point**: Template for users to create their own `.env`

### Phase 6: Git Setup

#### Step 6.1: Create `.gitignore`
```
__pycache__/
*.pyc
node_modules/
.env
db.sqlite3
```

**Purpose**: Prevents committing sensitive data and generated files

#### Step 6.2: Git Configuration
```bash
git config user.email "intern@example.com"
git config user.name "Tech Intern"
```

## 🔄 How Components Integrate

### Data Flow: Creating a Ticket

```
User enters description in React form
         ↓
[TicketForm.js] handleDescriptionBlur()
         ↓
[api.js] ticketAPI.classifyTicket(description)
         ↓
HTTP POST to http://backend:8000/api/tickets/classify/
         ↓
[views.py] classify_ticket() function
         ↓
[llm_service.py] LLMClassifier.classify_ticket()
         ↓
Anthropic Claude API (external)
         ↓
Returns {"suggested_category": "...", "suggested_priority": "..."}
         ↓
[TicketForm.js] updates category/priority dropdowns
         ↓
User submits form
         ↓
[api.js] ticketAPI.createTicket(formData)
         ↓
HTTP POST to http://backend:8000/api/tickets/
         ↓
[views.py] TicketViewSet.create()
         ↓
[serializers.py] validates data
         ↓
[models.py] saves to PostgreSQL
         ↓
Returns ticket with 201 status
         ↓
[TicketForm.js] triggers refresh
         ↓
[App.js] increments refreshTrigger
         ↓
[TicketList.js] and [Dashboard.js] re-fetch data
         ↓
UI updates to show new ticket and updated stats
```

### Data Flow: Filtering Tickets

```
User selects filter in React
         ↓
[TicketList.js] updates filters state
         ↓
useEffect triggers fetchTickets()
         ↓
[api.js] ticketAPI.getTickets(filters)
         ↓
HTTP GET to http://backend:8000/api/tickets/?category=billing&priority=high
         ↓
[views.py] TicketViewSet.get_queryset()
         ↓
Builds filtered query
         ↓
PostgreSQL executes query with WHERE clauses
         ↓
Returns filtered results
         ↓
[TicketList.js] updates tickets state
         ↓
UI re-renders with filtered tickets
```

### Data Flow: Statistics Dashboard

```
Dashboard component mounts
         ↓
useEffect triggers fetchStats()
         ↓
[api.js] ticketAPI.getStats()
         ↓
HTTP GET to http://backend:8000/api/tickets/stats/
         ↓
[views.py] TicketViewSet.stats() action
         ↓
PostgreSQL executes aggregation queries:
  - COUNT(*) for total
  - COUNT(*) WHERE status='open'
  - GROUP BY priority with COUNT
  - GROUP BY category with COUNT
         ↓
Returns aggregated statistics
         ↓
[Dashboard.js] updates stats state
         ↓
UI renders stats cards and breakdowns
```

## 🚀 Deployment Integration

### Docker Compose Startup Sequence

```
1. docker-compose up --build
         ↓
2. Build images:
   - backend/Dockerfile builds Django image
   - frontend/Dockerfile builds React image
   - postgres:15-alpine pulled from Docker Hub
         ↓
3. Start database container:
   - PostgreSQL starts
   - Health check runs every 5s
   - Waits until pg_isready succeeds
         ↓
4. Start backend container:
   - entrypoint.sh runs
   - Waits for database
   - Runs makemigrations
   - Runs migrate (creates tables with constraints)
   - Starts Django server on port 8000
         ↓
5. Start frontend container:
   - npm install runs (if needed)
   - npm start runs
   - Webpack compiles React app
   - Dev server starts on port 3000
         ↓
6. All services running and integrated:
   - Frontend → Backend (via proxy)
   - Backend → Database (via host 'db')
   - Backend → Anthropic API (via internet)
```

### Network Integration

```
Docker Network: support-ticket-system_default
├── db (postgres)          - Internal: 5432, External: 5432
├── backend (django)       - Internal: 8000, External: 8000
└── frontend (react)       - Internal: 3000, External: 3000

Communication:
- Frontend calls http://backend:8000/api/ (internal network)
- Backend calls postgresql://postgres:postgres@db:5432/ticketdb
- Users access http://localhost:3000 (external)
```

## 🔍 Verification Steps

### Step 1: Verify Docker Services
```bash
docker-compose ps

# Should show 3 services running:
# - ticket_db (healthy)
# - ticket_backend (running)
# - ticket_frontend (running)
```

### Step 2: Verify Database Connection
```bash
docker logs ticket_backend

# Should see:
# "Waiting for PostgreSQL..."
# "PostgreSQL is ready!"
# "Running migrations..."
# "Starting Django server..."
```

### Step 3: Verify API Endpoints
```bash
curl http://localhost:8000/api/tickets/

# Should return JSON array of tickets
```

### Step 4: Verify Frontend-Backend Integration
```bash
# Open browser to http://localhost:3000
# Open browser console (F12)
# Submit a ticket
# Should see POST request to /api/tickets/ with 201 response
```

### Step 5: Verify LLM Integration
```bash
# In browser, enter description in form
# Tab out of description field
# Should see POST request to /api/tickets/classify/
# Category/priority dropdowns should update
```

## 🎯 Common Integration Issues

### Issue 1: Backend Can't Connect to Database
**Symptom**: `django.db.utils.OperationalError: could not connect to server`

**Solution**:
```bash
# Check database is running
docker ps | grep postgres

# Check health status
docker inspect ticket_db | grep Health

# Ensure depends_on with health check in docker-compose.yml
```

### Issue 2: Frontend Can't Reach Backend
**Symptom**: `Network Error` in browser console

**Solution**:
```bash
# Check backend is running
docker logs ticket_backend

# Verify CORS is enabled in backend/config/settings.py:
CORS_ALLOW_ALL_ORIGINS = True

# Check API URL in frontend/src/api.js matches backend port
```

### Issue 3: LLM Classification Not Working
**Symptom**: Returns default category/priority always

**Solution**:
```bash
# Check API key is set
docker exec ticket_backend env | grep ANTHROPIC_API_KEY

# Add to .env file:
echo "ANTHROPIC_API_KEY=your-key" >> .env

# Restart services
docker-compose restart backend
```

### Issue 4: Database Tables Not Created
**Symptom**: `relation "tickets_ticket" does not exist`

**Solution**:
```bash
# Run migrations manually
docker exec -it ticket_backend python manage.py migrate

# Or rebuild from scratch
docker-compose down -v
docker-compose up --build
```

## 📝 Summary

This project integrates:

1. **PostgreSQL** - Database layer with constraints
2. **Django** - Backend API with business logic
3. **Django REST Framework** - RESTful API endpoints
4. **Anthropic Claude** - AI classification service
5. **React** - Frontend UI with components
6. **Docker** - Containerization and orchestration
7. **Axios** - HTTP client for API calls

All components communicate through well-defined interfaces:
- REST API (JSON over HTTP)
- PostgreSQL protocol
- Anthropic API (HTTP)
- Docker networking

The result is a fully integrated, containerized application that runs with a single command.
