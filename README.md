# Support Ticket System

A full-stack support ticket management system with AI-powered automatic categorization and priority suggestion using Anthropic's Claude API.

## Features

### Core Functionality
- ✅ **Submit Support Tickets** - Users can create tickets with title and description
- ✅ **AI-Powered Classification** - Automatic category and priority suggestions using Claude Sonnet 4
- ✅ **Filter & Search** - Filter by category, priority, status, and search by keywords
- ✅ **Status Management** - Update ticket status (open → in_progress → resolved → closed)
- ✅ **Real-time Statistics** - Dashboard with aggregated metrics and breakdowns
- ✅ **Responsive Design** - Works on desktop and mobile devices

### Technical Highlights
- Database-level aggregation for statistics (no Python loops)
- Graceful LLM failure handling with sensible defaults
- Field validation at both database and application levels
- RESTful API with proper status codes
- Docker containerization for easy deployment

## Tech Stack

- **Backend**: Django 4.2 + Django REST Framework + PostgreSQL
- **Frontend**: React 18 with Hooks
- **LLM**: Anthropic Claude Sonnet 4 (claude-sonnet-4-20250514)
- **Infrastructure**: Docker + Docker Compose

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Anthropic API key (optional for LLM features)

### Setup Instructions

1. **Clone the repository** (or unzip the submitted folder)
   ```bash
   cd support-ticket-system
   ```

2. **Set up environment variables** (optional - for LLM features)
   ```bash
   cp .env.example .env
   # Edit .env and add your Anthropic API key
   ```

3. **Start the application**
   ```bash
   docker-compose up --build
   ```

   This single command will:
   - Start PostgreSQL database
   - Run Django migrations automatically
   - Start the Django backend on port 8000
   - Start the React frontend on port 3000

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000/api/
   - Django Admin: http://localhost:8000/admin/

The app is fully functional even without an API key - it will use default categorization.

## API Endpoints

### Tickets
- `GET /api/tickets/` - List all tickets (supports filtering and search)
  - Query params: `?category=`, `?priority=`, `?status=`, `?search=`
- `POST /api/tickets/` - Create a new ticket (returns 201)
- `PATCH /api/tickets/<id>/` - Update a ticket
- `GET /api/tickets/stats/` - Get aggregated statistics

### Classification
- `POST /api/tickets/classify/` - Classify ticket description via LLM
  - Request: `{"description": "I can't login"}`
  - Response: `{"suggested_category": "account", "suggested_priority": "high"}`

## LLM Integration - Design Decisions

### Why Anthropic Claude?

I chose **Anthropic Claude Sonnet 4** for several reasons:

1. **Superior Reasoning**: Claude excels at understanding context and nuance in support tickets
2. **Structured Outputs**: Reliable JSON formatting for category/priority classification
3. **Low Latency**: Fast response times for real-time suggestions
4. **Cost-Effective**: Sonnet 4 offers excellent price/performance for this use case
5. **Safety**: Built-in safety features for handling user-generated content

### Prompt Engineering

The classification prompt is carefully designed to:
- Provide clear category definitions with examples
- Define priority levels based on business impact
- Request structured JSON output for reliable parsing
- Use temperature=0 for deterministic classification

Key prompt features:
```python
# Categories defined with clear criteria
- billing: Payments, invoices, refunds
- technical: Bugs, errors, system issues
- account: Login, permissions, profile
- general: Questions, feedback, requests

# Priority based on impact
- critical: System down, security issue
- high: Important functionality broken
- medium: Moderate issue with workaround
- low: Minor issue or general inquiry
```

### Error Handling Strategy

The LLM integration implements robust error handling:

1. **Graceful Degradation**: If LLM fails, returns sensible defaults (general/medium)
2. **Timeout Protection**: Catches API timeouts and connection errors
3. **Response Validation**: Validates category/priority values before accepting
4. **Fallback Parsing**: Attempts text extraction if JSON parsing fails
5. **Logging**: Comprehensive error logging for debugging

This ensures the ticket system **never blocks** on LLM failures - users can always submit tickets.

## Database Design Decisions

### Constraints at Database Level

All field constraints are enforced in PostgreSQL using Django's `CheckConstraint`:

```python
constraints = [
    models.CheckConstraint(
        check=models.Q(category__in=['billing', 'technical', 'account', 'general']),
        name='valid_category'
    ),
    # Similar for priority and status
]
```

This ensures data integrity even if application code is bypassed.

### Indexing Strategy

Indexes on frequently queried fields:
- `created_at` (DESC) - For sorting by newest
- `category`, `priority`, `status` - For filtering
- Composite index on `(category, priority)` - For combined filters

### Statistics with DB-Level Aggregation

The `/api/tickets/stats/` endpoint uses Django ORM's `aggregate()` and `annotate()`:

```python
# Count by priority - NO Python loops
priority_counts = all_tickets.values('priority').annotate(
    count=Count('id')
).order_by('priority')
```

This is **critical for performance** - aggregation happens in PostgreSQL, not Python.

## Frontend Architecture

### Component Structure

```
App.js (Main container)
├── TicketForm.js (Create tickets + LLM integration)
├── Dashboard.js (Statistics display)
└── TicketList.js (List, filter, search, update)
```

### State Management

- **Local State**: Using React Hooks (`useState`, `useEffect`)
- **Refresh Strategy**: Parent component triggers child refresh via `refreshTrigger` prop
- **No Redux**: Not needed for this scope - props and callbacks are sufficient

### UX Highlights

1. **Auto-Classification**: LLM classifies on description blur for real-time feedback
2. **Loading States**: Visual indicators during API calls
3. **Inline Editing**: Status changes directly in ticket card
4. **Responsive Filters**: All filters can be combined for powerful search
5. **Character Counter**: Shows remaining characters for title (200 max)

## Development Process

### Commit History

The git history shows incremental development:
1. Initial Django backend with models and API
2. LLM service integration
3. React frontend components
4. Docker configuration
5. Documentation and polish

### Testing Approach

Manual testing covered:
- ✅ Ticket CRUD operations
- ✅ Filtering and search combinations
- ✅ LLM classification with various descriptions
- ✅ LLM failure scenarios (invalid API key)
- ✅ Status updates
- ✅ Statistics accuracy
- ✅ Docker deployment

## Project Structure

```
support-ticket-system/
├── backend/
│   ├── config/              # Django project settings
│   ├── tickets/             # Tickets app
│   │   ├── models.py        # Ticket model with constraints
│   │   ├── views.py         # API views with DB aggregation
│   │   ├── serializers.py   # DRF serializers
│   │   ├── llm_service.py   # Claude API integration
│   │   └── urls.py          # URL routing
│   ├── Dockerfile
│   ├── requirements.txt
│   └── entrypoint.sh        # Auto-migration script
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── api.js           # API client
│   │   ├── App.js           # Main app
│   │   └── index.css        # Styling
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml       # Orchestration
├── .env.example             # Environment template
└── README.md                # This file
```

## Known Limitations & Future Enhancements

### Current Limitations
- No user authentication (single-tenant)
- No ticket assignment to agents
- No file attachments
- No email notifications
- No real-time updates (WebSocket)

### Possible Enhancements
- Multi-user support with authentication
- Ticket assignment and routing
- Comment threads on tickets
- Email integration (send/receive)
- Advanced analytics and reporting
- Bulk operations
- Export to CSV/PDF

## Troubleshooting

### LLM Not Working
- Check ANTHROPIC_API_KEY in .env or docker-compose.yml
- Verify API key is valid at https://console.anthropic.com/
- Check backend logs: `docker logs ticket_backend`
- App works without API key (uses defaults)

### Database Connection Issues
- Ensure PostgreSQL is healthy: `docker ps`
- Check logs: `docker logs ticket_db`
- Try: `docker-compose down -v && docker-compose up --build`

### Frontend Not Loading
- Check if backend is running on port 8000
- Check for CORS issues in browser console
- Verify API_BASE_URL in frontend/src/api.js

### Port Conflicts
- If ports 3000, 5432, or 8000 are in use, modify docker-compose.yml
- Update frontend API URL accordingly

## Performance Considerations

- **Database**: Indexes on all filterable fields
- **Queries**: N+1 queries avoided with select_related/prefetch_related where needed
- **API**: Pagination available (100 items per page)
- **Frontend**: Debouncing could be added for search input
- **Caching**: Not implemented but could cache stats endpoint

## Security Notes

**This is a development setup. For production:**
- Change Django SECRET_KEY
- Set DEBUG=False
- Use environment-specific settings
- Add rate limiting
- Implement authentication
- Use HTTPS
- Rotate database credentials
- Don't expose database port
- Add input sanitization
- Implement CSRF protection properly

## License

This is an assessment project - no license specified.

## Contact

For questions about this implementation, refer to the commit history and inline code comments.

---

**Total Development Time**: 3 hours
**Lines of Code**: ~2000+ across backend and frontend
**Docker Services**: 3 (PostgreSQL, Django, React)
