# 🎫 Support Ticket System

A full-stack support ticket management system with AI-powered automatic categorization using OpenAI GPT-4.

![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![Django](https://img.shields.io/badge/django-4.2-green.svg)
![React](https://img.shields.io/badge/react-18.2-blue.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)

## ✨ Features

### Core Functionality
- 🤖 **AI-Powered Classification** - Automatic category and priority suggestions using OpenAI GPT-4
- 📊 **Real-time Statistics** - Dashboard with aggregated metrics and breakdowns
- 🔍 **Advanced Filtering** - Filter by category, priority, status, and search keywords
- ⚡ **Instant Updates** - Change ticket status with live UI updates
- 🐳 **Docker Ready** - Complete containerization for easy deployment
- 🎨 **Responsive Design** - Clean, modern interface built with React

### Technical Highlights
- Database-level aggregation for statistics (no Python loops)
- Graceful AI failure handling with sensible defaults
- Field validation at both database and application levels
- RESTful API with proper status codes
- Docker containerization for easy deployment

## 🚀 Tech Stack

- **Backend**: Django 4.2 + Django REST Framework + PostgreSQL 15
- **Frontend**: React 18 with Hooks
- **AI**: OpenAI GPT-4o-mini
- **Infrastructure**: Docker + Docker Compose

## 📦 Quick Start

### Prerequisites
- Docker Desktop installed and running
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository**
```bash
   git clone https://github.com/yourusername/support-ticket-system.git
   cd support-ticket-system
```

2. **Set up environment variables**
```bash
   cp .env.example .env
```
   
   Edit `.env` and add your OpenAI API key:
```env
   OPENAI_API_KEY=sk-proj-your-key-here
```

3. **Start the application**
```bash
   docker-compose up --build
```

   This single command will:
   - Start PostgreSQL database
   - Run Django migrations automatically
   - Start Django backend on port 8000
   - Start React frontend on port 3000

4. **Access the application**
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000/api/
   - **Admin Panel**: http://localhost:8000/admin/

That's it! 🎉

## 📖 Usage

### Creating a Ticket

1. Fill in the **Title** and **Description**
2. Click outside the description field
3. The AI will automatically suggest a **Category** and **Priority** 🤖
4. You can override the AI suggestions if needed
5. Click **Submit Ticket**

### AI Classification Examples

| Description | AI Suggestion |
|-------------|---------------|
| "I can't login to my account" | Category: **Account**, Priority: **High** |
| "I was charged twice for my subscription" | Category: **Billing**, Priority: **High** |
| "The entire website is down" | Category: **Technical**, Priority: **Critical** |
| "How do I change my password?" | Category: **Account**, Priority: **Medium** |
| "Feature request for dark mode" | Category: **General**, Priority: **Low** |

### Managing Tickets

- **Filter** by category, priority, or status using dropdown menus
- **Search** for keywords in ticket titles and descriptions
- **Update status** by clicking the status dropdown on any ticket (Open → In Progress → Resolved → Closed)
- **View statistics** in the real-time dashboard

## 🔧 API Endpoints

### Tickets

- `GET /api/tickets/` - List all tickets with optional filtering
  - Query params: `?category=`, `?priority=`, `?status=`, `?search=`
  - Example: `/api/tickets/?category=technical&priority=high`
- `POST /api/tickets/` - Create a new ticket (returns 201)
- `PATCH /api/tickets/<id>/` - Update a ticket
- `GET /api/tickets/stats/` - Get aggregated statistics

### AI Classification

- `POST /api/tickets/classify/` - Classify ticket description using AI
  - Request: `{"description": "I can't login to my account"}`
  - Response: `{"suggested_category": "account", "suggested_priority": "high"}`

## 🤖 AI Integration Details

### Why OpenAI GPT-4?

We chose **OpenAI GPT-4o-mini** for several reasons:

1. **Excellent Understanding**: GPT-4 excels at understanding context and nuance in support tickets
2. **Reliable JSON Output**: Consistent structured responses for category/priority classification
3. **Fast Response Time**: Low latency (~200-500ms) for real-time suggestions
4. **Cost-Effective**: GPT-4o-mini offers great price/performance for classification tasks
5. **Wide Availability**: Easy to get API keys and well-documented

### Prompt Design

The classification prompt is engineered to:
- Provide clear category definitions with examples
- Define priority levels based on business impact
- Request JSON-only output for reliable parsing
- Use temperature=0 for deterministic classification

**Categories:**
- `billing`: Issues related to payments, invoices, charges, refunds
- `technical`: Technical problems, bugs, errors, system issues
- `account`: Account access, login issues, password resets, profile management
- `general`: General questions, feedback, feature requests

**Priority Levels:**
- `critical`: System completely down, major security issue, complete loss of service
- `high`: Important functionality broken, significant business impact
- `medium`: Moderate issue affecting some features, workaround available
- `low`: Minor issue, cosmetic problem, general inquiry

### Error Handling

Robust error handling ensures the system **never blocks** on AI failures:

1. ✅ **Graceful Degradation**: Returns defaults (general/medium) if AI fails
2. ✅ **Timeout Protection**: Catches API timeouts and connection errors
3. ✅ **Response Validation**: Validates category/priority values before accepting
4. ✅ **Fallback Parsing**: Extracts values from text if JSON parsing fails
5. ✅ **Comprehensive Logging**: Logs all errors for debugging

**Users can always submit tickets**, even if AI is unavailable!

## 🗄️ Database Design

### Data Model - Ticket

| Field | Type | Constraints |
|-------|------|-------------|
| `id` | Integer | Primary key, auto-increment |
| `title` | CharField | Max 200 characters, required |
| `description` | TextField | Required |
| `category` | CharField | Choices: billing, technical, account, general |
| `priority` | CharField | Choices: low, medium, high, critical |
| `status` | CharField | Choices: open, in_progress, resolved, closed (default: open) |
| `created_at` | DateTime | Auto-set on creation |
| `updated_at` | DateTime | Auto-updated on save |

### Database Constraints

All constraints are enforced at **PostgreSQL level** using Django's `CheckConstraint`:
```python
constraints = [
    models.CheckConstraint(
        check=models.Q(category__in=['billing', 'technical', 'account', 'general']),
        name='valid_category'
    ),
    models.CheckConstraint(
        check=models.Q(priority__in=['low', 'medium', 'high', 'critical']),
        name='valid_priority'
    ),
    models.CheckConstraint(
        check=models.Q(status__in=['open', 'in_progress', 'resolved', 'closed']),
        name='valid_status'
    ),
]
```

This ensures **data integrity** even if application code is bypassed.

### Performance Optimizations

**Indexes** on frequently queried fields:
- `created_at` (DESC) - For sorting by newest first
- `category`, `priority`, `status` - For filtering
- Composite index on `(category, priority)` - For combined filters

**Database-Level Aggregation** in statistics endpoint:
```python
# NO Python loops - all aggregation in PostgreSQL
priority_counts = all_tickets.values('priority').annotate(
    count=Count('id')
)
```

This is **critical for performance** at scale!

## ⚛️ Frontend Architecture

### Component Structure
```
App.js (Main container)
├── TicketForm.js (Create tickets + AI integration)
├── Dashboard.js (Statistics display)
└── TicketList.js (List, filter, search, update)
```

### State Management

- **Local State**: Using React Hooks (`useState`, `useEffect`)
- **Refresh Strategy**: Parent component triggers child refresh via `refreshTrigger` prop
- **No Redux**: Props and callbacks are sufficient for this scope

### UX Features

1. 🤖 **Auto-Classification**: AI classifies on description blur for real-time feedback
2. ⏳ **Loading States**: Visual indicators during API calls
3. ✏️ **Inline Editing**: Status changes directly in ticket card without page reload
4. 🔍 **Combined Filters**: All filters work together for powerful search
5. 📊 **Real-time Stats**: Dashboard updates automatically when tickets change

## 📁 Project Structure
```
support-ticket-system/
├── backend/                    # Django backend
│   ├── config/                # Django project settings
│   │   ├── settings.py        # Database, CORS, API keys
│   │   ├── urls.py            # Root URL routing
│   │   └── wsgi.py            # WSGI application
│   ├── tickets/               # Main Django app
│   │   ├── models.py          # Ticket model with constraints
│   │   ├── views.py           # API views with DB aggregation
│   │   ├── serializers.py     # DRF serializers
│   │   ├── llm_service.py     # OpenAI GPT-4 integration
│   │   ├── urls.py            # App URL routing
│   │   └── admin.py           # Django admin config
│   ├── Dockerfile             # Backend container
│   ├── requirements.txt       # Python dependencies
│   ├── manage.py              # Django CLI
│   └── entrypoint.sh          # Auto-migration script
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── TicketForm.js  # Create tickets with AI
│   │   │   ├── TicketList.js  # List/filter tickets
│   │   │   └── Dashboard.js   # Statistics display
│   │   ├── App.js             # Main application
│   │   ├── api.js             # Backend API client
│   │   ├── index.js           # React entry point
│   │   └── index.css          # Global styles
│   ├── public/
│   │   └── index.html         # HTML template
│   ├── Dockerfile             # Frontend container
│   └── package.json           # Node dependencies
├── docker-compose.yml         # Multi-container orchestration
├── .env                       # Environment variables (API keys)
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🛠️ Development

### Running Locally (Without Docker)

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

### Making Changes

Docker volumes enable **live code reloading**:
- Edit files in `backend/` or `frontend/`
- Changes are reflected automatically
- No need to rebuild containers

### Database Migrations
```bash
# Create new migrations
docker exec -it ticket_backend python manage.py makemigrations

# Apply migrations
docker exec -it ticket_backend python manage.py migrate
```

## 🧪 Testing

### Test Cases

1. **Billing Issue**: "I was charged twice for my subscription"
   - Expected: Category: Billing, Priority: High

2. **Critical Technical Issue**: "The entire website is down for all users"
   - Expected: Category: Technical, Priority: Critical

3. **Account Access**: "I forgot my password and can't reset it"
   - Expected: Category: Account, Priority: Medium

4. **Feature Request**: "It would be nice to have a dark mode option"
   - Expected: Category: General, Priority: Low

### Manual Testing Checklist

- [ ] Create ticket with AI suggestions
- [ ] Override AI suggestions manually
- [ ] Filter tickets by category
- [ ] Filter by priority and status
- [ ] Search for keywords
- [ ] Combine multiple filters
- [ ] Update ticket status
- [ ] View dashboard statistics
- [ ] Test without API key (defaults)

## 🚨 Troubleshooting

### AI Not Working

**Symptoms**: Dropdowns don't change, no AI suggestions

**Solutions**:
1. Check API key is set in `.env` file
2. Verify key is valid at https://platform.openai.com/api-keys
3. Check backend logs: `docker logs ticket_backend`
4. Look for errors in browser console (F12)
5. **Note**: System works without AI (uses defaults)

### Port Already in Use

**Error**: `port is already allocated`

**Solution**:
```bash
# Stop the containers
docker-compose down

# Change ports in docker-compose.yml if needed
# Or stop the conflicting application
```

### Database Connection Issues

**Symptoms**: Backend can't connect to database

**Solutions**:
```bash
# Check database is running
docker ps | grep postgres

# View database logs
docker logs ticket_db

# Reset everything
docker-compose down -v
docker-compose up --build
```

### Frontend Not Loading

**Symptoms**: Blank page or connection errors

**Solutions**:
```bash
# Check backend is running
docker ps

# View backend logs
docker logs ticket_backend

# Rebuild frontend
docker-compose build --no-cache frontend
docker-compose up
```

## 🔐 Environment Variables

Create a `.env` file in the root directory:
```env
# OpenAI API Key (Required for AI features)
OPENAI_API_KEY=sk-proj-your-openai-key-here

# Database Configuration (Optional - defaults provided)
POSTGRES_DB=ticketdb
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

**Without API Key**: System works perfectly with default categorization (general/medium)

## 🚀 Future Enhancements

### Planned Features
- [ ] User authentication and multi-tenant support
- [ ] Ticket assignment to support agents
- [ ] File attachments (images, documents)
- [ ] Email notifications
- [ ] Comment threads on tickets
- [ ] Advanced analytics and reporting
- [ ] Bulk operations (close multiple tickets)
- [ ] Export to CSV/PDF
- [ ] Real-time updates with WebSockets
- [ ] Mobile app (React Native)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OpenAI](https://openai.com/) for GPT-4 API
- [Django](https://www.djangoproject.com/) for the excellent web framework
- [React](https://reactjs.org/) for the powerful UI library
- [Docker](https://www.docker.com/) for containerization

## 📧 Contact

Your Name - your.email@example.com

Project Link: [https://github.com/yourusername/support-ticket-system](https://github.com/yourusername/support-ticket-system)

---

**Built with ❤️ using Django, React, and OpenAI GPT-4**
