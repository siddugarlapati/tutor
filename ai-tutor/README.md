# AI Tutor - Self-Hosted for Colleges

**Production-grade AI tutoring system for 100k+ students using only open-source tools.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)

## Features

✅ **RAG-Enhanced Tutoring** - Combines syllabus knowledge with real-time web content  
✅ **Student Progress Tracking** - Monitors mastery levels and adapts teaching style  
✅ **Source Citations** - Every answer includes references to sources  
✅ **Self-Hosted** - No API costs, runs on your infrastructure  
✅ **Scalable** - Handles 100k+ students with horizontal scaling  
✅ **Production-Ready** - Monitoring, logging, health checks included  

## Quick Start

```bash
# 1. Setup (one-time)
cd ai-tutor
./scripts/setup.sh

# 2. Start all services
docker-compose up -d

# 3. Pull LLM model (4.7GB download)
docker exec ai-tutor-llm ollama pull llama3.1:8b

# 4. Initialize database
docker exec ai-tutor-app python scripts/init_db.py

# 5. Load sample syllabus
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course CS101 \
  --file data/sample_syllabus.txt \
  --topic "Course Overview"

# 6. Test the system
docker exec ai-tutor-app python scripts/test_system.py
```

**Access**: http://localhost:8000  
**API Docs**: http://localhost:8000/docs

## Example Usage

```bash
# Send a message to the tutor
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STUDENT001",
    "course_code": "CS101",
    "message": "What is a Python list?"
  }'

# Check student progress
curl http://localhost:8000/api/progress/student/STUDENT001

# View system statistics
curl http://localhost:8000/api/admin/stats
```

## Architecture Overview

```
┌─────────────┐
│ Load        │
│ Balancer    │
└──────┬──────┘
       │
   ┌───┴────┬────────┬────────┐
   │        │        │        │
┌──▼──┐  ┌──▼──┐  ┌──▼──┐  ┌──▼──┐
│ Web │  │ Web │  │ Web │  │ Web │
│ App │  │ App │  │ App │  │ App │
└──┬──┘  └──┬──┘  └──┬──┘  └──┬──┘
   │        │        │        │
   └────┬───┴────┬───┴────┬───┘
        │        │        │
   ┌────▼───┐ ┌──▼───┐ ┌──▼────┐
   │Postgres│ │Qdrant│ │ Redis │
   └────────┘ └──────┘ └───────┘
        │
   ┌────▼────┐
   │   LLM   │
   │ Server  │
   └─────────┘
```

**Tech Stack**:
- **Web**: FastAPI (Python)
- **LLM**: Ollama/vLLM with Llama 3.1 8B
- **Vector DB**: Qdrant
- **Database**: PostgreSQL
- **Cache**: Redis
- **Tasks**: Celery
- **Crawler**: Scrapy

## Documentation

- 📖 [Quick Start Guide](QUICK_START.md) - Get running in 5 minutes
- 🏗️ [Architecture Design](../ARCHITECTURE.md) - Full system design
- 🚀 [Deployment Guide](DEPLOYMENT.md) - Production deployment
- 📊 [Implementation Summary](IMPLEMENTATION_SUMMARY.md) - What was built

## Project Structure

```
ai-tutor/
├── app/                      # FastAPI application
│   ├── api/                 # REST endpoints
│   │   ├── chat.py          # Chat with tutor
│   │   ├── progress.py      # Progress tracking
│   │   └── admin.py         # Admin dashboard
│   ├── services/            # Business logic
│   │   ├── llm_service.py   # LLM integration
│   │   ├── rag_service.py   # RAG retrieval
│   │   └── state_service.py # State management
│   ├── models/              # Database models
│   ├── prompts/             # Prompt templates
│   └── main.py              # Application entry
├── workers/                 # Background tasks
│   ├── crawler.py           # Web crawler
│   ├── indexer.py           # Vector indexing
│   └── analytics.py         # Analytics
├── scripts/                 # Utilities
│   ├── setup.sh             # Setup script
│   ├── init_db.py           # DB initialization
│   └── load_syllabus.py     # Load content
├── data/                    # Data files
├── docker-compose.yml       # Development setup
└── requirements.txt         # Dependencies
```

## Hardware Requirements

**Development/Pilot (100 students)**:
- 1× Server with NVIDIA GPU (24GB VRAM)
- 32GB RAM, 16 CPU cores
- 500GB SSD

**Production (100k students)**:
- 4× GPU servers (NVIDIA A40/A100)
- 128GB RAM per server
- 2TB NVMe SSD
- Load balancer

**Cost**: ~$150k first year, ~$100k/year after

## Key Features

### 1. RAG-Enhanced Responses
- Retrieves relevant context from syllabus and web
- Hybrid search (60% syllabus, 40% web)
- Automatic source citations
- Freshness scoring for web content

### 2. Student Progress Tracking
- Per-topic mastery levels (0.0 to 1.0)
- Confusion detection
- Learning style adaptation
- Progress analytics

### 3. Web Content Updates
- Daily crawling of whitelisted domains
- Automatic deduplication
- Content chunking and indexing
- Quarterly cleanup

### 4. Admin Dashboard
- System statistics
- Per-course analytics
- Service health monitoring
- Manual crawler triggers

### 5. Production Features
- Prometheus metrics
- Health checks
- Rate limiting
- Error tracking
- Logging

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/

# Format code
black app/ workers/

# Type checking
mypy app/

# Run locally (without Docker)
uvicorn app.main:app --reload
```

## Scaling

**Phase 1** (0-1k students): 1 server, CPU inference  
**Phase 2** (1k-10k): Add GPU, 2 app instances  
**Phase 3** (10k-50k): 2 GPUs, 4 app instances  
**Phase 4** (50k-100k): 4 GPUs, 8+ app instances  

See [DEPLOYMENT.md](DEPLOYMENT.md) for details.

## Security

- Rate limiting (10 msg/min per student)
- Input sanitization
- SQL injection prevention
- Session management
- HTTPS enforcement (production)
- Secret key rotation

## Monitoring

- Request latency and throughput
- LLM token usage
- Error rates
- Active users
- Database performance
- Cache hit rates

**Dashboards**: Prometheus + Grafana

## Troubleshooting

See [QUICK_START.md](QUICK_START.md#troubleshooting) for common issues.

**Quick checks**:
```bash
# Service health
curl http://localhost:8000/api/admin/health/services

# System test
docker exec ai-tutor-app python scripts/test_system.py

# View logs
docker-compose logs -f app
```

## Contributing

This is a reference implementation. Adapt for your college's needs:

1. Customize prompt templates (`app/prompts/`)
2. Add your crawler targets (`workers/crawler.py`)
3. Integrate with your SSO
4. Build a frontend UI
5. Add domain-specific features

## License

MIT License - See LICENSE file

## Support

- 📧 Issues: GitHub Issues
- 📚 Docs: See `/docs` folder
- 💬 Discussions: GitHub Discussions

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Ollama](https://ollama.ai/)
- [Qdrant](https://qdrant.tech/)
- [PostgreSQL](https://www.postgresql.org/)
- [Celery](https://docs.celeryq.dev/)

## Citation

If you use this in research or production:

```bibtex
@software{ai_tutor_2024,
  title = {AI Tutor: Self-Hosted Educational System},
  year = {2024},
  url = {https://github.com/your-org/ai-tutor}
}
```

---

**Ready to deploy!** 🚀 See [QUICK_START.md](QUICK_START.md) to begin.
