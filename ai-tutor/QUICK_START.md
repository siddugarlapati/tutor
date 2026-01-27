# Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- NVIDIA GPU with 24GB+ VRAM (for production)
- 16GB+ RAM
- 100GB+ free disk space

## 5-Minute Setup (Development)

```bash
# 1. Clone and navigate
cd ai-tutor

# 2. Run setup
./scripts/setup.sh

# 3. Start services
docker-compose up -d

# 4. Wait for services to be ready (30-60 seconds)
docker-compose ps

# 5. Pull LLM model (one-time, ~5GB download)
docker exec ai-tutor-llm ollama pull llama3.1:8b

# 6. Initialize database
docker exec ai-tutor-app python scripts/init_db.py

# 7. Load sample syllabus
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course CS101 \
  --file data/sample_syllabus.txt \
  --topic "Course Overview"

# 8. Test the system
docker exec ai-tutor-app python scripts/test_system.py
```

## Test the API

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. Send a Chat Message
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STUDENT001",
    "course_code": "CS101",
    "message": "What is Python?"
  }'
```

### 3. Check Student Progress
```bash
curl http://localhost:8000/api/progress/student/STUDENT001
```

### 4. View System Stats (Admin)
```bash
curl http://localhost:8000/api/admin/stats
```

### 5. Interactive API Docs
Open in browser: http://localhost:8000/docs

## Example Conversation

```bash
# Start a conversation
SESSION_ID=$(curl -s -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "TEST001",
    "course_code": "CS101",
    "message": "Can you explain what a list is in Python?"
  }' | jq -r '.session_id')

echo "Session ID: $SESSION_ID"

# Continue conversation
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d "{
    \"student_id\": \"TEST001\",
    \"course_code\": \"CS101\",
    \"session_id\": \"$SESSION_ID\",
    \"message\": \"Can you give me an example?\"
  }"

# View conversation history
curl http://localhost:8000/api/chat/session/$SESSION_ID
```

## Load Your Own Syllabus

### From PDF
```bash
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course CS101 \
  --file /path/to/syllabus.pdf \
  --topic "Full Syllabus"
```

### From Text File
```bash
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course MATH101 \
  --file /path/to/syllabus.txt \
  --topic "Calculus Basics"
```

### From Word Document
```bash
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course PHYS101 \
  --file /path/to/syllabus.docx \
  --topic "Mechanics"
```

## Trigger Web Crawler Manually

```bash
curl -X POST http://localhost:8000/api/admin/crawler/trigger
```

## View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f ollama
docker-compose logs -f worker

# Last 100 lines
docker-compose logs --tail=100 app
```

## Stop Services

```bash
# Stop all
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

## Troubleshooting

### LLM Not Responding
```bash
# Check if model is loaded
docker exec ai-tutor-llm ollama list

# Pull model again
docker exec ai-tutor-llm ollama pull llama3.1:8b

# Restart LLM service
docker restart ai-tutor-llm
```

### Database Connection Error
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart database
docker restart ai-tutor-db

# Reinitialize
docker exec ai-tutor-app python scripts/init_db.py
```

### Out of Memory
```bash
# Check memory usage
docker stats

# Reduce LLM context window in .env
LLM_MAX_TOKENS=1000

# Restart services
docker-compose restart
```

### Slow Responses
```bash
# Check if GPU is being used
docker exec ai-tutor-llm nvidia-smi

# Check LLM logs
docker logs ai-tutor-llm

# Consider using smaller model
docker exec ai-tutor-llm ollama pull llama3.1:7b
```

## Development Workflow

### Make Code Changes
```bash
# Edit files in app/ or workers/
nano app/services/llm_service.py

# Restart to apply changes
docker-compose restart app
```

### Run Tests
```bash
docker exec ai-tutor-app pytest tests/
```

### Access Database
```bash
docker exec -it ai-tutor-db psql -U tutor_admin -d ai_tutor

# Example queries
SELECT COUNT(*) FROM students;
SELECT * FROM courses;
SELECT * FROM chat_sessions ORDER BY started_at DESC LIMIT 10;
```

### Access Redis
```bash
docker exec -it ai-tutor-redis redis-cli

# Example commands
KEYS *
GET session:*
FLUSHDB  # Clear cache
```

### Access Qdrant
```bash
# Web UI
open http://localhost:6333/dashboard

# API
curl http://localhost:6333/collections
```

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for full production setup.

Quick checklist:
- [ ] Change all passwords in .env
- [ ] Set up HTTPS with valid certificates
- [ ] Configure firewall
- [ ] Set up monitoring (Prometheus + Grafana)
- [ ] Configure backups
- [ ] Load test with expected traffic
- [ ] Set up alerting
- [ ] Document runbooks

## Getting Help

1. Check logs: `docker-compose logs -f`
2. Run system test: `docker exec ai-tutor-app python scripts/test_system.py`
3. Check service health: `curl http://localhost:8000/api/admin/health/services`
4. Review [ARCHITECTURE.md](../ARCHITECTURE.md) for design details
5. Review [DEPLOYMENT.md](DEPLOYMENT.md) for production issues

## Next Steps

1. Load your actual course syllabi
2. Configure web crawler targets
3. Set up monitoring dashboards
4. Build a frontend UI
5. Integrate with college SSO
6. Run pilot with real students

Happy tutoring! 🎓
