# Production Deployment Guide

## Pre-Deployment Checklist

### 1. Environment Configuration

Create `.env` file with production values:

```bash
# Generate secure JWT secret (minimum 32 characters)
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Copy .env.example to .env
cp .env.example .env
```

**Update these values in `.env`:**
- `JWT_SECRET`: Use generated secure key (NOT the default!)
- `DATABASE_URL`: Your PostgreSQL connection string
- `REDIS_URL`: Your Redis connection string  
- `MINIO_ENDPOINT`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`: Your object storage credentials
- `COOKIE_DOMAIN`: Your production domain (e.g., `yourdomain.com`)

**Update CORS origins in `backend/app/main.py`:**
```python
allow_origins=[
    "https://yourdomain.com",
    "https://www.yourdomain.com",
]
```

### 2. Database Migrations

Migrations run automatically on startup. To run manually:

```bash
cd backend
alembic upgrade head
```

**Verify migration 006 (pgvector index) applied:**
```sql
\d face_registrations
-- Should show idx_face_registrations_embedding_ivfflat
```

### 3. Test Suite Validation

**Backend tests:**
```bash
cd backend
pytest -v
# Expected: 36 tests passing
```

**Frontend tests:**
```bash
cd frontend
npm test -- --run
# Expected: 9 tests passing
```

### 4. Environment Validation

```bash
cd backend
python -m app.validate_env
# Should output: ✓ All required environment variables are set
```

---

## Docker Deployment

### Development (Local)

```bash
docker-compose up --build
```

Services will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- MinIO Console: http://localhost:9001

### Production (Docker Swarm / Kubernetes)

#### Option A: Docker Compose (Simple)

1. Update `.env` with production values
2. Update CORS in `backend/app/main.py`
3. **Important**: Set restart policies in `docker-compose.yml`:
   ```yaml
   restart: unless-stopped
   ```
4. Deploy:
   ```bash
   docker-compose -f docker-compose.yml up -d
   ```

#### Option B: Docker Swarm

```bash
docker stack deploy -c docker-compose.yml attendance
```

#### Option C: Kubernetes

Create Kubernetes manifests from docker-compose:
```bash
kompose convert -f docker-compose.yml
kubectl apply -f .
```

---

## Reverse Proxy Setup (nginx)

**Recommended**: Put services behind nginx for SSL/TLS termination.

### nginx Configuration

```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:3000;
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Backend API
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # File upload limits
    client_max_body_size 10M;
}
```

---

## Security Hardening

### 1. Rate Limiting

Already implemented in code:
- Registration: 5 attempts/hour per IP
- Login: 10 attempts/minute per IP

**Note**: If behind nginx, ensure `X-Forwarded-For` header is set for accurate IP tracking.

### 2. Firewall Rules

Only expose necessary ports:
- 80/443 (HTTP/HTTPS) - Public
- 8000 (Backend) - Internal only if behind nginx
- 3000 (Frontend) - Internal only if behind nginx
- 5432 (PostgreSQL) - Internal only
- 6379 (Redis) - Internal only
- 9000/9001 (MinIO) - Internal only

### 3. Database Security

**PostgreSQL**:
```sql
-- Create read-only user for analytics
CREATE USER analytics_ro WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE attendance_db TO analytics_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_ro;
```

**Enable SSL**:
```bash
# In postgresql.conf
ssl = on
ssl_cert_file = '/path/to/server.crt'
ssl_key_file = '/path/to/server.key'
```

### 4. Redis Security

```bash
# In redis.conf
requirepass your_secure_redis_password
bind 127.0.0.1  # Only listen on localhost
```

### 5. MinIO Security

- Use strong access/secret keys
- Enable HTTPS
- Restrict bucket policies

---

## Monitoring Setup

### Health Check Endpoints

- Backend: `GET /api/health`
- Returns: `{"status": "ok", "database": "connected"}`

### Prometheus Metrics (Optional)

Install `prometheus-fastapi-instrumentator`:
```bash
pip install prometheus-fastapi-instrumentator
```

Add to `backend/app/main.py`:
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

Metrics available at: `GET /metrics`

### Logging

Backend uses Python logging. Configure in production:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/attendance_api.log'),
        logging.StreamHandler()
    ]
)
```

### Log Aggregation

Use ELK stack or similar:
- **Elasticsearch**: Store logs
- **Logstash**: Process logs
- **Kibana**: Visualize logs

---

## Backup Strategy

### Database Backups

**Automated daily backups**:
```bash
#!/bin/bash
# backup-db.sh
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="/backups/attendance_db_$TIMESTAMP.sql"

pg_dump -h postgres -U attendance attendance_db > $BACKUP_FILE
gzip $BACKUP_FILE

# Keep only last 7 days
find /backups -name "attendance_db_*.sql.gz" -mtime +7 -delete
```

**Add to crontab**:
```bash
0 2 * * * /path/to/backup-db.sh
```

### MinIO Backups

Use MinIO replication or `mc mirror`:
```bash
mc mirror minio/face-images s3.backup.provider/attendance-backup
```

---

## Performance Tuning

### PostgreSQL

```sql
-- Increase shared_buffers for better caching
-- In postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 16MB

-- Vacuum regularly
vacuum_cost_delay = 0
autovacuum_max_workers = 4
```

### Redis

```bash
# In redis.conf
maxmemory 512mb
maxmemory-policy allkeys-lru
```

### pgvector Index Tuning

For larger datasets (>100k faces), adjust IVFFlat lists:
```sql
-- Drop old index
DROP INDEX idx_face_registrations_embedding_ivfflat;

-- Create with more lists (rule of thumb: sqrt(rows))
CREATE INDEX idx_face_registrations_embedding_ivfflat
ON face_registrations
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 1000);
```

---

## Scaling Considerations

### Horizontal Scaling

**Backend**: Stateless, can run multiple instances behind load balancer
```bash
docker-compose up --scale backend=3
```

**Frontend**: Next.js can be scaled similarly
```bash
docker-compose up --scale frontend=2
```

**Redis**: Use Redis Sentinel or Cluster for HA

**PostgreSQL**: Use replication (primary + read replicas)

### Caching

Add Redis caching for analytics:
```python
# Example: Cache KPIs for 5 minutes
import json
from redis import Redis

def get_kpis_cached(db: Session):
    r = Redis.from_url(settings.redis_url)
    cached = r.get("analytics:kpis")
    if cached:
        return json.loads(cached)
    
    kpis = calculate_kpis(db)  # Expensive query
    r.setex("analytics:kpis", 300, json.dumps(kpis))
    return kpis
```

---

## Troubleshooting

### InsightFace Model Download Fails

```bash
# Pre-download model
docker exec -it attendance-backend python -c "
from insightface.app import FaceAnalysis
app = FaceAnalysis(name='buffalo_l')
app.prepare(ctx_id=0)
"
```

### Database Connection Issues

```bash
# Test connection
docker exec -it attendance-backend python -c "
from app.database import verify_connection
print(verify_connection())
"
```

### Redis Connection Issues

```bash
# Test connection
docker exec -it attendance-redis redis-cli ping
# Should return: PONG
```

### MinIO Bucket Missing

```bash
# Manually create bucket
docker exec -it attendance-backend python -c "
from app.services.minio_service import ensure_bucket
ensure_bucket()
print('Bucket created')
"
```

---

## Rollback Procedure

### Database Rollback

```bash
# Rollback last migration
cd backend
alembic downgrade -1

# Rollback to specific version
alembic downgrade <revision_id>
```

### Application Rollback

```bash
# Docker: Use previous image tag
docker-compose down
docker-compose -f docker-compose.yml up -d --build --force-recreate

# Git: Revert to previous commit
git revert HEAD
docker-compose up --build -d
```

---

## Support & Maintenance

### Regular Maintenance Tasks

**Weekly**:
- Review error logs
- Check disk space
- Verify backups completed

**Monthly**:
- Update dependencies (security patches)
- Review analytics for anomalies
- Optimize database (VACUUM ANALYZE)

**Quarterly**:
- Load testing
- Security audit
- Dependency major version updates

---

## Contact & Documentation

- **API Documentation**: `https://yourdomain.com/api/docs` (Swagger UI)
- **System Health**: `https://yourdomain.com/api/health`
- **Support**: support@yourdomain.com

---

## Final Notes

✅ **System is production-ready** with proper:
- Authentication & authorization
- Rate limiting & CORS
- Error handling & logging
- Performance optimization (pgvector index)
- File upload limits
- Environment validation
- Comprehensive testing

⚠️ **Before going live**:
1. Change JWT_SECRET to secure random value
2. Update CORS origins to production domains
3. Enable SSL/TLS certificates
4. Set up monitoring & alerting
5. Test backup/restore procedures
6. Conduct load testing in staging

🚀 **Deploy with confidence!**
