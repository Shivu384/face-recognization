# Face Recognition Attendance System - Client Runbook

This document explains how the project runs in day-to-day use, how the system starts, what each service does, and what the client should expect after deployment.

## 1. What The System Is

The project is a web-based face recognition attendance platform. It is designed to:

- authenticate users securely
- register faces in multiple angles
- recognize faces in real time
- mark attendance automatically
- manage classes, users, and attendance sessions
- provide reports and analytics
- keep an audit trail of important actions

The system is split into a frontend application and a backend API, with supporting infrastructure for data storage, caching, and image storage.

## 2. Main Services

When the project runs, Docker Compose starts five services:

| Service | Purpose | Default Port |
|---|---|---|
| Frontend | User interface built with Next.js | 3000 |
| Backend | API built with FastAPI | 8000 |
| PostgreSQL | Stores users, classes, sessions, attendance, and face embeddings | 5432 |
| Redis | Used for caching and session-related support | 6379 |
| MinIO | Stores uploaded face images and related files | 9000 / 9001 |

### Service Roles

- Frontend: displays login, dashboard, face registration, live attendance, user management, class management, analytics, and reports.
- Backend: handles authentication, face processing, attendance logic, reporting, and WebSocket updates.
- PostgreSQL: stores structured application data.
- Redis: supports fast temporary data handling and attendance/session logic.
- MinIO: stores uploaded face images in an S3-compatible object store.

## 3. How The Project Starts

The recommended startup path is:

```bash
cp .env.example .env
docker compose up --build
```

### What happens during startup

1. Docker reads the environment values from `.env`.
2. PostgreSQL, Redis, and MinIO start first.
3. The backend starts after the database and Redis health checks pass.
4. The backend validates required environment variables.
5. The backend runs database migrations automatically.
6. The backend ensures the MinIO bucket exists.
7. The frontend starts and connects to the backend API.

This means the client does not need to run separate database migration commands during normal startup. The backend handles that at launch.

## 4. Startup Sequence In Detail

### Backend startup behavior

On startup, the backend performs these actions:

- checks that required environment variables are present
- runs Alembic migrations up to the latest version
- prepares MinIO storage for face image uploads
- starts serving the API

If required environment values are missing, the backend stops early with a clear configuration error. This prevents a partially running system.

### Frontend startup behavior

The frontend is built as a standalone Next.js app. At runtime it:

- loads the UI in the browser
- routes unauthenticated users to the login page
- redirects authenticated users to the dashboard
- calls the backend API using the configured backend URL
- listens for real-time attendance updates over WebSocket

## 5. User Journey

### 5.1 Login and Authentication

1. The user opens the web app in a browser.
2. If the user is not logged in, the middleware sends them to the login page.
3. The user enters email and password.
4. The backend verifies credentials and returns access and refresh tokens.
5. The frontend stores the access token in cookies and hydrates the user session.
6. Authenticated users are redirected to the dashboard.

### 5.2 Face Registration

1. The user opens the face registration page.
2. The user uploads a face image for a specific angle.
3. The backend validates the file type and size.
4. The backend extracts a face embedding from the image.
5. The image is uploaded to MinIO.
6. The embedding and image reference are stored in PostgreSQL.
7. The user can repeat this process for multiple angles to improve recognition accuracy.

### 5.3 Attendance Session Creation

1. An admin or teacher creates an attendance session.
2. The session is associated with a class if needed.
3. The session can be started and ended from the system.
4. While a session is active, recognition events can mark attendance.

### 5.4 Recognition and Attendance Marking

1. A registered face is presented to the system.
2. The backend compares the face embedding against stored embeddings.
3. If a match is found, the user is identified.
4. Attendance is recorded for the active session.
5. The live attendance feed updates in real time through WebSocket.
6. Duplicate marks are suppressed within the configured window to avoid repeated entries.

### 5.5 Reporting and Analytics

1. Admins and teachers open the analytics or reports sections.
2. The backend queries attendance data and aggregates the results.
3. The dashboard displays KPIs, trends, class-level summaries, and heatmaps.
4. Reports can be exported as CSV for offline use or record keeping.

## 6. What The Client Sees In The Browser

The client-facing web application includes:

- login and registration pages
- a dashboard shell with sidebar and topbar navigation
- user management screens
- class management screens
- face registration screens
- live attendance screens
- analytics pages
- reporting pages

Protected pages require a valid access token. If the token is missing, the user is redirected back to the login page.

## 7. Key API Endpoints Used During Runtime

These are the main endpoints the frontend and backend use during normal operation:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `POST /api/faces/register`
- `GET /api/faces`
- `POST /api/sessions`
- `GET /api/sessions`
- `GET /api/sessions/active`
- `PATCH /api/sessions/{session_id}/end`
- `POST /api/recognition/recognize`
- `POST /api/attendance/mark`
- `GET /api/attendance/history`
- `GET /api/analytics/kpis`
- `GET /api/analytics/trend`
- `GET /api/analytics/by-class`
- `GET /api/analytics/by-day-of-week`
- `GET /api/analytics/heatmap`
- `GET /api/reports/attendance`
- `GET /api/reports/attendance/export`
- `WS /api/ws`

## 8. Environment Configuration

The project expects a `.env` file in the root of the repository. The sample values are stored in `.env.example`.

### Required backend variables

- `DATABASE_URL`
- `REDIS_URL`
- `MINIO_ENDPOINT`
- `MINIO_ACCESS_KEY`
- `MINIO_SECRET_KEY`
- `JWT_SECRET`

### Important frontend variables

- `NEXT_PUBLIC_API_URL`
- `BACKEND_URL`

### Production note

The default `JWT_SECRET` value in `.env.example` is only a placeholder. It must be replaced before production use.

## 9. Access URLs In Local Development

After startup, the main local URLs are:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health
- MinIO console: http://localhost:9001

## 10. Production Run Model

For production, the system is intended to run behind a reverse proxy such as nginx.

### Recommended production behavior

- expose the web app over HTTPS
- keep PostgreSQL, Redis, and MinIO internal to the network
- restrict CORS to approved domains
- use a secure `JWT_SECRET`
- store production credentials in the environment, not in source control

### Reverse proxy usage

The reverse proxy should:

- serve the frontend publicly
- forward `/api` requests to the backend
- forward WebSocket traffic correctly
- terminate TLS/SSL

## 11. Operational Checks

The client can expect the following checks to be available:

- backend health endpoint for service status
- automatic environment validation at startup
- automatic migration execution on backend boot
- automatic creation of the MinIO bucket
- rate limiting on authentication endpoints
- validation errors returned in a consistent format

## 12. Security Features In Normal Operation

The system includes these protections during runtime:

- JWT authentication with access and refresh tokens
- rate limiting on registration and login
- role-based access control for admin, teacher, and student roles
- CORS restrictions for approved origins
- input validation on API requests
- global error handling to avoid leaking internal details

## 13. Typical End-To-End Flow

In a normal client deployment, the system runs like this:

1. The infrastructure containers start.
2. The backend validates config and applies migrations.
3. The frontend comes online and waits for user sign-in.
4. Admins create classes and sessions.
5. Users register their faces.
6. A live session starts.
7. The system recognizes faces and marks attendance.
8. The dashboard updates in real time.
9. Reports and analytics are available for review and export.

## 14. Client Summary

The project runs as a containerized web platform with a clean separation between the user interface, API logic, data storage, and file storage. For the client, the key point is that they access a browser-based application, while the backend handles authentication, face recognition, attendance creation, and reporting automatically in the background.

If you want, I can also turn this into a shorter executive version or a more formal client handover document.