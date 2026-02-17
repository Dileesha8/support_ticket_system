# Architecture and Data Flow Documentation

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                            │
│                      http://localhost:3000                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/HTTPS
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      REACT FRONTEND                              │
│                    (Docker Container)                            │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────────┐         │
│  │TicketForm  │  │  TicketList  │  │   Dashboard     │         │
│  │ Component  │  │  Component   │  │   Component     │         │
│  └─────┬──────┘  └──────┬───────┘  └────────┬────────┘         │
│        │                │                    │                   │
│        └────────────────┴────────────────────┘                   │
│                         │                                        │
│                    ┌────▼─────┐                                 │
│                    │  api.js  │  (Axios HTTP Client)            │
│                    └────┬─────┘                                 │
└─────────────────────────┼──────────────────────────────────────┘
                          │
                          │ REST API Calls
                          │ (JSON over HTTP)
                          │
┌─────────────────────────▼──────────────────────────────────────┐
│                    DJANGO BACKEND                                │
│                   (Docker Container)                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                      API Layer                           │  │
│  │  ┌───────────────┐  ┌──────────────┐  ┌─────────────┐  │  │
│  │  │TicketViewSet  │  │  classify_   │  │   stats()   │  │  │
│  │  │  (CRUD API)   │  │  ticket()    │  │  endpoint   │  │  │
│  │  └───────┬───────┘  └──────┬───────┘  └──────┬──────┘  │  │
│  └──────────┼──────────────────┼──────────────────┼─────────┘  │
│             │                  │                  │             │
│  ┌──────────▼──────────────────▼──────────────────▼─────────┐  │
│  │              Business Logic Layer                        │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │Serializers  │  │ LLMClassifier│  │  Aggregation │   │  │
│  │  │  (DRF)      │  │   Service    │  │    Logic     │   │  │
│  │  └──────┬──────┘  └──────┬───────┘  └──────┬───────┘   │  │
│  └─────────┼─────────────────┼──────────────────┼───────────┘  │
│            │                 │                  │               │
│  ┌─────────▼─────────────────┘                  │               │
│  │     Data Layer                               │               │
│  │  ┌──────────────┐                           │               │
│  │  │Ticket Model  │◄──────────────────────────┘               │
│  │  └──────┬───────┘                                           │
│  └─────────┼───────────────────────────────────────────────────┘
└────────────┼────────────────────────────────────────────────────┘
             │                          │
             │ PostgreSQL Protocol      │ HTTPS
             │                          │
┌────────────▼──────────┐    ┌─────────▼──────────┐
│   POSTGRESQL DB       │    │   ANTHROPIC API    │
│  (Docker Container)   │    │  Claude Sonnet 4   │
│  ┌─────────────────┐  │    │  (External Cloud)  │
│  │  tickets_ticket │  │    └────────────────────┘
│  │     (Table)     │  │
│  └─────────────────┘  │
└───────────────────────┘
```

## 📊 Component Breakdown

### Frontend Components (React)

```
App.js (Root Component)
│
├── State Management
│   └── refreshTrigger (integer)
│       Purpose: Coordinate updates across components
│       Updates: When new ticket created
│
├── TicketForm.js
│   ├── Local State
│   │   ├── formData: {title, description, category, priority}
│   │   ├── isSubmitting: boolean
│   │   └── isClassifying: boolean
│   │
│   ├── API Calls
│   │   ├── POST /api/tickets/classify/ (on description blur)
│   │   └── POST /api/tickets/ (on form submit)
│   │
│   └── User Interactions
│       ├── Type title → Update formData.title
│       ├── Type description → Update formData.description
│       ├── Blur description → Call classify API
│       ├── AI updates dropdowns → User can override
│       └── Click Submit → Create ticket
│
├── Dashboard.js
│   ├── Local State
│   │   └── stats: {total, open, avg, breakdowns}
│   │
│   ├── API Calls
│   │   └── GET /api/tickets/stats/
│   │
│   ├── Props
│   │   └── refreshTrigger (triggers re-fetch)
│   │
│   └── Displays
│       ├── Total Tickets (stat card)
│       ├── Open Tickets (stat card)
│       ├── Avg Per Day (stat card)
│       ├── Priority Breakdown (table)
│       └── Category Breakdown (table)
│
└── TicketList.js
    ├── Local State
    │   ├── tickets: array of ticket objects
    │   └── filters: {category, priority, status, search}
    │
    ├── API Calls
    │   ├── GET /api/tickets/?filters (on mount, filter change)
    │   └── PATCH /api/tickets/<id>/ (on status change)
    │
    ├── Props
    │   └── refreshTrigger (triggers re-fetch)
    │
    └── User Interactions
        ├── Select filter → Update filters state → Refetch
        ├── Type search → Update filters.search → Refetch
        └── Change status → PATCH request → Refetch
```

### Backend Components (Django)

```
Django Project (config/)
│
├── settings.py
│   ├── Database Configuration
│   │   └── PostgreSQL connection via environment variables
│   ├── Installed Apps
│   │   ├── rest_framework (DRF)
│   │   ├── corsheaders (CORS)
│   │   └── tickets (our app)
│   └── API Configuration
│       └── ANTHROPIC_API_KEY from environment
│
├── urls.py
│   └── Route /api/ to tickets.urls
│
└── wsgi.py
    └── WSGI application entry point

Tickets App (tickets/)
│
├── models.py
│   └── Ticket Model
│       ├── Fields: title, description, category, priority, status, created_at
│       ├── Choices: Defined for category, priority, status
│       ├── Constraints: CheckConstraints at DB level
│       └── Indexes: On created_at, category, priority, status
│
├── serializers.py
│   ├── TicketSerializer (full read)
│   ├── TicketCreateSerializer (for POST)
│   ├── TicketUpdateSerializer (for PATCH)
│   ├── ClassifyRequestSerializer (validate classify request)
│   └── ClassifyResponseSerializer (validate classify response)
│
├── views.py
│   ├── TicketViewSet (ModelViewSet)
│   │   ├── list() → GET /api/tickets/
│   │   │   └── Filtering: category, priority, status, search
│   │   ├── create() → POST /api/tickets/
│   │   │   └── Returns 201 with ticket data
│   │   ├── partial_update() → PATCH /api/tickets/<id>/
│   │   └── stats() → GET /api/tickets/stats/
│   │       └── DB-level aggregation using Count()
│   │
│   └── classify_ticket (function view)
│       └── POST /api/tickets/classify/
│           ├── Validate description
│           ├── Call LLMClassifier
│           └── Return category + priority
│
├── llm_service.py
│   └── LLMClassifier
│       ├── __init__(): Initialize Anthropic client
│       ├── classify_ticket(description)
│       │   ├── Build prompt with examples
│       │   ├── Call Claude API
│       │   ├── Parse JSON response
│       │   ├── Validate category/priority
│       │   └── Return classification or defaults
│       └── Error Handling
│           ├── APITimeoutError → defaults
│           ├── APIConnectionError → defaults
│           ├── JSONDecodeError → text extraction
│           └── General Exception → defaults
│
└── urls.py
    ├── Router for TicketViewSet
    └── Path for classify_ticket
```

## 🔄 Complete Data Flow Examples

### Example 1: Create Ticket with AI Classification

```
STEP 1: User Types Description
─────────────────────────────
Browser: User types "I can't login to my account"
         │
         ▼
React State: formData.description = "I can't login to my account"


STEP 2: AI Classification (on blur)
────────────────────────────────────
TicketForm.js: handleDescriptionBlur()
         │
         ▼
api.js: ticketAPI.classifyTicket(description)
         │
         ▼ HTTP POST
         │ Body: {"description": "I can't login to my account"}
         │
Backend: POST /api/tickets/classify/
         │
         ▼
views.py: classify_ticket(request)
         │
         ├─ Validate request with ClassifyRequestSerializer
         │
         ▼
llm_service.py: llm_classifier.classify_ticket(description)
         │
         ├─ Build prompt:
         │  "You are a support ticket classifier..."
         │  "Description: I can't login to my account"
         │  "Respond with JSON: {category, priority}"
         │
         ▼ HTTPS POST
         │
Anthropic API: Claude Sonnet 4 processes request
         │
         ├─ Analyzes description
         ├─ Identifies account-related issue
         ├─ Assesses as high priority (login issues)
         │
         ▼ Response
         │ {"category": "account", "priority": "high"}
         │
llm_service.py: Validates response
         │
         ├─ Check "account" in valid categories ✓
         ├─ Check "high" in valid priorities ✓
         │
         ▼
views.py: Return Response(classification)
         │
         ▼ HTTP 200
         │ Body: {"suggested_category": "account", "suggested_priority": "high"}
         │
api.js: Returns classification to component
         │
         ▼
TicketForm.js: Updates form state
         │
         ├─ formData.category = "account"
         ├─ formData.priority = "high"
         │
         ▼
Browser: Dropdowns update to show AI suggestions
         │
         └─ User can now accept or override


STEP 3: Submit Ticket
──────────────────────
Browser: User clicks "Submit Ticket"
         │
         ▼
TicketForm.js: handleSubmit(e)
         │
         ├─ Validate title not empty ✓
         ├─ Validate description not empty ✓
         ├─ Validate title <= 200 chars ✓
         │
         ▼
api.js: ticketAPI.createTicket(formData)
         │
         ▼ HTTP POST
         │ Body: {
         │   "title": "Cannot login",
         │   "description": "I can't login to my account",
         │   "category": "account",
         │   "priority": "high"
         │ }
         │
Backend: POST /api/tickets/
         │
         ▼
views.py: TicketViewSet.create(request)
         │
         ├─ Get TicketCreateSerializer
         │
         ▼
serializers.py: Validate data
         │
         ├─ Check title not empty ✓
         ├─ Check description not empty ✓
         ├─ Check category in choices ✓
         ├─ Check priority in choices ✓
         │
         ▼
models.py: Create Ticket object
         │
         ├─ title = "Cannot login"
         ├─ description = "I can't login to my account"
         ├─ category = "account"
         ├─ priority = "high"
         ├─ status = "open" (default)
         ├─ created_at = NOW() (auto)
         │
         ▼
PostgreSQL: INSERT INTO tickets_ticket
         │
         ├─ Check valid_category constraint ✓
         ├─ Check valid_priority constraint ✓
         ├─ Check valid_status constraint ✓
         ├─ Assign id = 42
         │
         ▼
models.py: Returns saved Ticket object
         │
         ▼
serializers.py: Serialize to JSON
         │
         ▼
views.py: Return Response(ticket, status=201)
         │
         ▼ HTTP 201 Created
         │ Body: {
         │   "id": 42,
         │   "title": "Cannot login",
         │   "description": "I can't login to my account",
         │   "category": "account",
         │   "priority": "high",
         │   "status": "open",
         │   "created_at": "2024-02-16T10:30:00Z"
         │ }
         │
api.js: Returns ticket to component
         │
         ▼
TicketForm.js: 
         │
         ├─ Show success message
         ├─ Clear form
         ├─ Call onTicketCreated(ticket)
         │
         ▼
App.js: handleTicketCreated()
         │
         ├─ setRefreshTrigger(prev => prev + 1)
         │
         ▼
Dashboard.js & TicketList.js:
         │
         ├─ useEffect detects refreshTrigger change
         ├─ Calls fetchStats() and fetchTickets()
         │
         ▼ HTTP GET requests
         │
Backend: Returns updated data
         │
         ▼
Browser: UI updates
         │
         ├─ Dashboard shows new total (43 tickets)
         ├─ Dashboard shows new open count (25 tickets)
         ├─ Dashboard updates category breakdown (account +1)
         ├─ Dashboard updates priority breakdown (high +1)
         ├─ TicketList shows new ticket at top
         │
         └─ Complete! User sees their ticket in the list
```

### Example 2: Filter Tickets

```
STEP 1: User Selects Filter
────────────────────────────
Browser: User selects "Category: Technical"
         │
         ▼
TicketList.js: handleFilterChange(e)
         │
         ├─ name = "category"
         ├─ value = "technical"
         │
         ▼
React State: setFilters({...filters, category: "technical"})
         │
         ├─ filters.category = "technical"
         ├─ filters.priority = ""
         ├─ filters.status = ""
         ├─ filters.search = ""
         │
         ▼
useEffect: Detects filters change
         │
         └─ Calls fetchTickets()


STEP 2: Fetch Filtered Tickets
───────────────────────────────
TicketList.js: fetchTickets()
         │
         ▼
api.js: ticketAPI.getTickets(filters)
         │
         ├─ Build URLSearchParams
         │  params.append('category', 'technical')
         │
         ▼ HTTP GET
         │ URL: /api/tickets/?category=technical
         │
Backend: GET /api/tickets/?category=technical
         │
         ▼
views.py: TicketViewSet.get_queryset()
         │
         ├─ queryset = Ticket.objects.all().order_by('-created_at')
         │
         ├─ Check query params:
         │  category = request.query_params.get('category')
         │  → "technical"
         │
         ├─ Apply filter:
         │  queryset = queryset.filter(category='technical')
         │
         ▼
PostgreSQL: Execute query
         │
         ├─ SELECT * FROM tickets_ticket
         ├─ WHERE category = 'technical'
         ├─ ORDER BY created_at DESC
         │
         ├─ Uses index on category column
         ├─ Returns matching rows
         │
         ▼
models.py: Returns QuerySet of Ticket objects
         │
         ▼
serializers.py: Serialize each ticket
         │
         ▼
views.py: Return Response(tickets)
         │
         ▼ HTTP 200
         │ Body: [
         │   {"id": 42, "category": "technical", ...},
         │   {"id": 38, "category": "technical", ...},
         │   {"id": 29, "category": "technical", ...}
         │ ]
         │
api.js: Returns ticket array
         │
         ▼
TicketList.js: setTickets(data)
         │
         ▼
Browser: Re-renders with filtered tickets
         │
         └─ Only technical tickets shown in list
```

### Example 3: Get Statistics

```
STEP 1: Dashboard Mounts
─────────────────────────
Dashboard.js: useEffect on mount
         │
         ▼
fetchStats()
         │
         ▼
api.js: ticketAPI.getStats()
         │
         ▼ HTTP GET
         │
Backend: GET /api/tickets/stats/


STEP 2: Calculate Statistics (DB Level)
────────────────────────────────────────
views.py: TicketViewSet.stats()
         │
         ├─ all_tickets = Ticket.objects.all()
         │
         ├─ TOTAL COUNT:
         │  total_tickets = all_tickets.count()
         │  
         │  PostgreSQL: SELECT COUNT(*) FROM tickets_ticket
         │  Result: 124
         │
         ├─ OPEN COUNT:
         │  open_tickets = all_tickets.filter(status='open').count()
         │  
         │  PostgreSQL: SELECT COUNT(*) FROM tickets_ticket WHERE status='open'
         │  Result: 67
         │
         ├─ AVERAGE PER DAY:
         │  first = all_tickets.order_by('created_at').first()
         │  last = all_tickets.order_by('-created_at').first()
         │  days = (last.created_at - first.created_at).days
         │  avg = total / days
         │  
         │  Result: 124 / 15 = 8.3
         │
         ├─ PRIORITY BREAKDOWN:
         │  priority_counts = all_tickets.values('priority').annotate(count=Count('id'))
         │  
         │  PostgreSQL: 
         │    SELECT priority, COUNT(id) as count
         │    FROM tickets_ticket
         │    GROUP BY priority
         │  
         │  Result: [
         │    {'priority': 'low', 'count': 30},
         │    {'priority': 'medium', 'count': 52},
         │    {'priority': 'high', 'count': 31},
         │    {'priority': 'critical', 'count': 11}
         │  ]
         │
         └─ CATEGORY BREAKDOWN:
            category_counts = all_tickets.values('category').annotate(count=Count('id'))
            
            PostgreSQL:
              SELECT category, COUNT(id) as count
              FROM tickets_ticket
              GROUP BY category
            
            Result: [
              {'category': 'billing', 'count': 28},
              {'category': 'technical', 'count': 55},
              {'category': 'account', 'count': 22},
              {'category': 'general', 'count': 19}
            ]


STEP 3: Return Statistics
──────────────────────────
views.py: Return Response(stats_dict)
         │
         ▼ HTTP 200
         │ Body: {
         │   "total_tickets": 124,
         │   "open_tickets": 67,
         │   "avg_tickets_per_day": 8.3,
         │   "priority_breakdown": {
         │     "low": 30,
         │     "medium": 52,
         │     "high": 31,
         │     "critical": 11
         │   },
         │   "category_breakdown": {
         │     "billing": 28,
         │     "technical": 55,
         │     "account": 22,
         │     "general": 19
         │   }
         │ }
         │
api.js: Returns stats object
         │
         ▼
Dashboard.js: setStats(data)
         │
         ▼
Browser: Renders statistics
         │
         ├─ Total Tickets card shows "124"
         ├─ Open Tickets card shows "67"
         ├─ Avg Per Day card shows "8.3"
         ├─ Priority table shows breakdown
         └─ Category table shows breakdown
```

## 🔐 Security & Error Handling Flow

### LLM Error Handling Example

```
User submits description
         │
         ▼
Frontend calls /api/tickets/classify/
         │
         ▼
Backend: llm_service.py
         │
         ├─ Try to initialize Anthropic client
         │  
         │  IF api_key is empty:
         │  ├─ Log warning
         │  └─ Return defaults {general, medium}
         │
         ├─ Try to call Claude API
         │  
         │  IF timeout:
         │  ├─ Catch APITimeoutError
         │  ├─ Log error
         │  └─ Return defaults {general, medium}
         │  
         │  IF connection error:
         │  ├─ Catch APIConnectionError
         │  ├─ Log error
         │  └─ Return defaults {general, medium}
         │  
         │  IF API error (invalid key, rate limit):
         │  ├─ Catch APIError
         │  ├─ Log error
         │  └─ Return defaults {general, medium}
         │
         ├─ Try to parse JSON response
         │  
         │  IF invalid JSON:
         │  ├─ Catch JSONDecodeError
         │  ├─ Log error
         │  ├─ Try text extraction fallback
         │  └─ Return best guess or defaults
         │
         ├─ Validate category/priority values
         │  
         │  IF invalid category:
         │  ├─ Log warning
         │  └─ Replace with 'general'
         │  
         │  IF invalid priority:
         │  ├─ Log warning
         │  └─ Replace with 'medium'
         │
         └─ Return valid classification
         
Frontend receives classification (always succeeds)
         │
         ├─ Updates dropdowns with suggestions
         └─ User can proceed to submit ticket

RESULT: Ticket submission NEVER blocked by LLM failures
```

## 📈 Performance Optimization

### Database Query Optimization

```
BAD (Python-level aggregation):
────────────────────────────────
tickets = Ticket.objects.all()  # Fetch all tickets
priority_breakdown = {}

for ticket in tickets:  # Loop in Python
    if ticket.priority not in priority_breakdown:
        priority_breakdown[ticket.priority] = 0
    priority_breakdown[ticket.priority] += 1

Problems:
├─ Fetches all tickets from database (memory intensive)
├─ Loops in Python (slow)
└─ Multiple passes for different breakdowns


GOOD (Database-level aggregation):
───────────────────────────────────
priority_breakdown = Ticket.objects.values('priority').annotate(
    count=Count('id')
)

PostgreSQL executes:
  SELECT priority, COUNT(id) as count
  FROM tickets_ticket
  GROUP BY priority

Benefits:
├─ Aggregation done in database (fast)
├─ Only summary data returned (low memory)
├─ Single query (efficient)
└─ Uses indexes (optimized)
```

This architecture ensures:
- ✅ Clean separation of concerns
- ✅ Scalable database queries
- ✅ Robust error handling
- ✅ Responsive user experience
- ✅ Easy to maintain and extend
