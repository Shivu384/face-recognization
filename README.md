# Face Recognition Attendance System

A production-ready face recognition-based attendance system with real-time tracking, analytics, and reporting.

## Features

### Core Functionality
- **Face Registration**: Multi-angle face capture and storage with pgvector embeddings
- **Real-time Recognition**: WebSocket-based live attendance tracking
- **Session Management**: Create and manage attendance sessions
- **Class Management**: Organize students into classes with enrollment tracking
- **Role-Based Access**: Admin, Teacher, and Student roles with granular permissions

### Analytics & Reporting
- **Analytics Dashboard**: KPIs, attendance trends, and visualizations
- **CSV Export**: Filtered attendance reports with date ranges
- **Audit Logging**: Complete activity tracking for compliance
- **Calendar Heatmap**: 90-day attendance visualization

### Security & Stability
- **Rate Limiting**: Protection against abuse on auth endpoints
- **CORS Hardening**: Explicit origin whitelisting
- **Error Boundaries**: Graceful error handling in UI
- **Input Validation**: Comprehensive request validation
- **JWT Authentication**: Secure token-based auth with refresh tokens

### User Experience
- **Loading Skeletons**: Smooth loading states
- **Toast Notifications**: Real-time user feedback
- **Dark Mode**: Complete dark theme support
- **Responsive Design**: Mobile-friendly interface

## Prerequisites

- Docker & Docker Compose
- (Optional) Node 20 and Python 3.11 for local dev

### Windows local backend note

The backend dependencies are validated against Python 3.11. If you create the backend virtual environment with Python 3.14 or newer, `pip install -r requirements.txt` may fail on packages that do not have compatible wheels yet, and `uvicorn` will not be installed.

Use Python 3.11 for the backend venv on Windows:

```bash
py -3.11 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

If `uvicorn` is not recognized, use `python -m uvicorn` instead of calling `uvicorn` directly.

If installation fails while building `insightface` with an error like `Microsoft Visual C++ 14.0 or greater is required`, install Microsoft C++ Build Tools first, then rerun:

```bash
pip install -r requirements.txt
```

For a no-compiler path on Windows, use Docker (`docker compose up --build`) instead of running the backend natively.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

- **Frontend:** http://localhost:3000  
- **Backend API:** http://localhost:8000  
- **Backend health:** http://localhost:8000/api/health  
- **API docs:** http://localhost:8000/docs  
- **MinIO console:** http://localhost:9001 (minioadmin / minioadmin)

## Services

| Service    | Image / Stack        | Port(s)   | Volume        | Description |
|-----------|----------------------|-----------|---------------|-------------|
| Frontend  | Next.js 14, TS, Tailwind | 3000  | —             | React-based UI with App Router |
| Backend   | FastAPI, Python 3.11 | 8000      | —             | REST API with async support |
| PostgreSQL| pgvector/pgvector:pg15 | 5432   | postgres_data | Database with vector extensions |
| Redis     | redis:7-alpine       | 6379      | redis_data    | Session storage and caching |
| MinIO     | minio/minio          | 9000, 9001| minio_data    | S3-compatible object storage |

## Tech Stack

### Backend
- FastAPI 0.109.2
- SQLAlchemy 2.0.25 with Alembic migrations
- InsightFace for face recognition
- pgvector for face embeddings
- slowapi for rate limiting
- pytest for testing

### Frontend
- Next.js 14.2.3 with TypeScript
- Tailwind CSS 3.4.1
- Zustand for state management
- vitest for testing
- Native SVG charts (no heavy dependencies)

## Testing

**Backend tests:**
```bash
cd backend
pytest
```

**Frontend tests:**
```bash
cd frontend
npm test
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user (rate limited: 5/hour)
- `POST /api/auth/login` - Login (rate limited: 10/minute)
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - Logout
- `GET /api/auth/me` - Get current user

### Face Management
- `POST /api/faces/register` - Register face with multiple angles
- `GET /api/faces` - List user's face registrations

### Sessions
- `POST /api/sessions` - Create attendance session (admin/teacher)
- `GET /api/sessions` - List sessions
- `POST /api/sessions/{id}/start` - Start session
- `POST /api/sessions/{id}/stop` - Stop session

### Recognition
- `POST /api/recognition/recognize` - Recognize face and mark attendance

### Attendance
- `GET /api/attendance/history` - Get attendance history with filters

### Users (Admin only)
- `GET /api/users` - List users with filtering
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Classes (Admin/Teacher)
- `GET /api/classes` - List classes
- `POST /api/classes` - Create class
- `GET /api/classes/{id}` - Get class details
- `PUT /api/classes/{id}` - Update class
- `DELETE /api/classes/{id}` - Delete class
- `POST /api/classes/{id}/enrollments` - Bulk enroll students
- `GET /api/classes/{id}/enrollments` - List enrollments

### Analytics (Admin/Teacher)
- `GET /api/analytics/kpis` - Key performance indicators
- `GET /api/analytics/trend` - 30-day attendance trend
- `GET /api/analytics/by-class` - Attendance by class
- `GET /api/analytics/by-day-of-week` - Attendance by day
- `GET /api/analytics/heatmap` - 90-day calendar heatmap

### Reports (Admin/Teacher)
- `GET /api/reports/attendance` - Generate attendance report
- `GET /api/reports/attendance/export` - Export report as CSV

### SMS Notifications
- `POST /api/sms/send` - Send SMS to a user (admin/teacher)
- `POST /api/sms/send-bulk` - Bulk send SMS (admin/teacher)
- `GET /api/sms/notifications` - List SMS history
- `GET /api/sms/stats` - SMS delivery statistics (admin/teacher)
- `POST /api/sms/templates` - Create SMS template (admin/teacher)
- `GET /api/sms/templates` - List templates (admin/teacher)
- `PUT /api/sms/templates/{id}` - Update template (admin/teacher)
- `DELETE /api/sms/templates/{id}` - Delete template (admin)
- `GET /api/sms/preferences` - Get user SMS preferences
- `PUT /api/sms/preferences` - Update user SMS preferences

### Chatbot
- `POST /api/chatbot/message` - Send message and get bot response
- `GET /api/chatbot/sessions` - List chat sessions
- `GET /api/chatbot/sessions/{id}` - Get session with messages
- `DELETE /api/chatbot/sessions/{id}` - Delete chat session
- `POST /api/chatbot/faqs` - Create FAQ entry (admin/teacher)
- `GET /api/chatbot/faqs` - List FAQ entries
- `PUT /api/chatbot/faqs/{id}` - Update FAQ (admin/teacher)
- `DELETE /api/chatbot/faqs/{id}` - Delete FAQ (admin)

### WebSocket
- `WS /ws` - Real-time attendance feed

## Development StatusAll Phases)

- [x] All services start with `docker compose up`
- [x] Authentication system functional
- [x] Face registration working with multi-angle capture
- [x] Real-time recognition operational
- [x] Live attendance feed via WebSocket
- [x] Session management complete
- [x] User and class management operational
- [x] Analytics dashboard with real data
- [x] CSV export working
- [x] Audit logging implemented
- [x] Rate limiting active
- [x] Error handling comprehensive
- [x] Tests written and passing
- [x] Accessibility improvements made
- [x] Loading states implemented
- [x] Health check endpoint
- [x] Basic UI shell
- [x] SMS notifications system
- [x] Chatbot assistant

#### Phase 1: Authentication System
- [x] JWT-based authentication
- [x] User registration and login
- [x] Token refresh mechanism
- [x] Role-based access control
- [x] Secure password hashing

#### Phase 2: Face Recognition Core
- [x] InsightFace integration
- [x] Multi-angle face registration
- [x] Face embedding extraction
- [x] pgvector storage
- [x] Similarity search

#### Phase 3: Live Attendance
- [x] WebSocket real-time feed
- [x] Camera integration
- [x] Face recognition from video
- [x] Session management
- [x] Deduplication logic

#### Phase 4: User & Class Management
- [x] User CRUD operations
- [x] User filtering and search
- [x] Class CRUD operations
- [x] Student enrollment
- [x] Attendance history tracking

#### Phase 5: Analytics Dashboard
- [x] KPI calculations
- [x] 30-day attendance trends
- [x] Class-wise analytics
- [x] Day-of-week patterns
- [x] 90-day calendar heatmap
- [x] Auto-refresh dashboards

#### Phase 6: Reports & Notifications
- [x] CSV export functionality
- [x] Advanced filtering
- [x] Audit logging system
- [x] Toast notification system
- [x] Report generation

#### Phase 7: Polish & Security
- [x] Rate limiting (slowapi)
- [x] CORS hardening
- [x] Global exception handlers
- [x] Backend pytest tests (11 test cases)
- [x] Frontend vitest tests
- [x] Error boundaries
- [x] Loading skeletons
- [x] Accessibility improvements
- [x] TypeScript error fixes

#### Phase 8: SMS & Chatbot
- [x] SMS notification service with Twilio integration
- [x] SMS template management (CRUD)
- [x] Bulk SMS sending
- [x] SMS delivery tracking and statistics
- [x] User SMS preference management (opt-in/out)
- [x] Event-driven SMS helpers (attendance, reminders, absentee)
- [x] Chatbot with keyword-based intent detection
- [x] Live data queries (attendance, sessions, classes)
- [x] Chat session persistence and history
- [x] FAQ management system with keyword matching
- [x] Chatbot frontend with conversation UI
- [x] SMS dashboard with tabs (History, Send, Templates, Preferences)
- [x] Alembic migration for 6 new tables
- [x] Backend tests for SMS (12 test cases)
- [x] Backend tests for Chatbot (14 test cases)

## Security Features

### Rate Limiting
- Registration: 5 attempts per hour per IP
- Login: 10 attempts per minute per IP
- Automatic 429 responses on exceeded limits

### CORS Configuration
- Explicit origin whitelisting
- Credentials support enabled
- Secure headers configuration

### Input Validation
- Pydantic schemas for all requests
- Global validation error handlers
- Structured error responses

### Error Handling
- React error boundaries
- Global exception handlers
- User-friendly error messages
- Console error logging for debugging

## Production Checklist

- [x] Rate limiting configured
- [x] CORS properly restricted
- [x] Error handling implemented
- [x] Backend tests passing
- [x] Frontend tests created
- [x] Accessibility attributes added
- [x] Loading states implemented
- [x] TypeScript errors resolved
- [ ] Environment variables documented
- [ ] Deployment guide created
- [ ] Performance testing
- [ ] Security audit

## Completion Criteria (All Phases)

- [x] `docker compose up` starts all services  
- [x] Backend exposes `GET /api/health` → 200  
- [x] Database connection verified in health response  
- [x] Docker volumes persist data  
- [x] InsightFace dependency installed in backend (not used yet)  
- [x] Frontend loads at localhost:3000 with sidebar + topbar shell  

## Local Development (without Docker)

**Backend:**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
# Set DATABASE_URL, REDIS_URL, etc. in .env
uvicorn app.main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## Project Layout

```
├── docker-compose.yml   # All services
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt  # includes insightface
│   ├── alembic.ini
│   ├── alembic/
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       └── api/
│           └── health.py
└── frontend/
    ├── Dockerfile
    ├── app/              # Next.js 14 App Router
    │   ├── layout.tsx    # Sidebar + Topbar shell
    │   ├── page.tsx
    │   └── globals.css
    └── components/
        ├── Sidebar.tsx
        └── Topbar.tsx
```
