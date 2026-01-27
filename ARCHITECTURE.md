# AI Tutor Architecture - Self-Hosted for 100k Students

## Executive Summary

This is a **modular monolith** design (not microservices) because:
- Easier to debug and maintain with limited DevOps resources
- Lower operational overhead (fewer moving parts)
- Can scale vertically first, then horizontally if needed
- Simpler deployment for college IT teams

**Core Philosophy**: Simple, robust, debuggable. No fancy distributed systems until proven necessary.

---

## 1. HIGH-LEVEL ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────┐
│                         LOAD BALANCER (nginx)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│  Web Server 1  │  │  Web Server 2   │  │  Web Server N  │
│  (FastAPI)     │  │  (FastAPI)      │  │  (FastAPI)     │
└───────┬────────┘  └────────┬────────┘  └───────┬────────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│   PostgreSQL   │  │  Qdrant Vector  │  │  Redis Cache   │
│   (Student     │  │  DB (RAG)       │  │  (Sessions)    │
│    Progress)   │  │                 │  │                │
└────────────────┘  └─────────────────┘  └────────────────┘
                             │
                    ┌────────▼────────┐
                    │  LLM Server     │
                    │  (vLLM/Ollama)  │
                    │  Llama 3.1 8B   │
                    └─────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    BACKGROUND WORKERS (Celery)                   │
├─────────────────────────────────────────────────────────────────┤
│  • Web Crawler (daily)                                          │
│  • Vector DB Indexer (after crawl)                              │
│  • Analytics Aggregator (hourly)                                │
└─────────────────────────────────────────────────────────────────┘
```


---

## 2. SERVICE BREAKDOWN (Modular Monolith)

### Core Application (FastAPI)
```
app/
├── api/              # REST endpoints
│   ├── chat.py       # Chat with tutor
│   ├── progress.py   # Student progress tracking
│   └── admin.py      # Admin dashboard
├── services/
│   ├── llm_service.py        # LLM interaction layer
│   ├── rag_service.py        # RAG retrieval logic
│   ├── state_service.py      # Student state management
│   └── citation_service.py   # Source tracking
├── models/           # Database models (SQLAlchemy)
├── prompts/          # Prompt templates
└── config.py         # Configuration
```

### Background Workers (Celery)
```
workers/
├── crawler.py        # Web scraping
├── indexer.py        # Vector DB updates
└── analytics.py      # Usage stats
```

**Why monolith?**
- Single codebase = easier debugging
- Shared code (no duplication)
- Atomic transactions across features
- College IT can deploy one app, not 10 services

---

## 3. TECH STACK WITH JUSTIFICATION

### Application Layer
- **FastAPI** (Python)
  - Fast, async, type-safe
  - Easy to learn for college developers
  - Great docs generation
  - Handles 10k+ req/sec per instance

### LLM Serving
- **vLLM** (primary) or **Ollama** (fallback)
  - vLLM: Production-grade, batching, 2-3x faster
  - Ollama: Easier setup, good for pilot
  - Model: **Llama 3.1 8B Instruct** or **Mistral 7B v0.3**
  - Why 8B? Fits in 24GB VRAM, fast inference, good quality

### Vector Database
- **Qdrant** (self-hosted)
  - Pure Rust, fast, stable
  - Easy Docker deployment
  - Good filtering (metadata)
  - Better than Chroma for production

### Primary Database
- **PostgreSQL 15+**
  - Rock solid, college IT knows it
  - JSONB for flexible state storage
  - pgvector extension (backup vector search)
  - Handles 100k students easily

### Cache Layer
- **Redis**
  - Session management
  - Rate limiting
  - Hot data caching (syllabus chunks)

### Web Crawler
- **Scrapy** + **Playwright** (for JS sites)
  - Scrapy: Robust, async, battle-tested
  - Playwright: Handles modern JS-heavy sites
  - Custom deduplication logic

### Task Queue
- **Celery** + **Redis** (broker)
  - Standard Python async tasks
  - Cron-like scheduling
  - Retry logic built-in

### Monitoring
- **Prometheus** + **Grafana**
  - Self-hosted metrics
  - LLM latency, token usage, errors
  - Student activity dashboards


---

## 6. WEB CRAWLING & UPDATE STRATEGY

### Crawler Architecture
```python
# Target sites (whitelist approach)
CRAWL_TARGETS = {
    "documentation": [
        "docs.python.org",
        "developer.mozilla.org",
        "docs.oracle.com/javase"
    ],
    "tech_blogs": [
        "martinfowler.com",
        "blog.cloudflare.com",
        "engineering.fb.com"
    ],
    "research": [
        "arxiv.org/list/cs.AI/recent"
    ]
}
```

### Crawl Strategy
- **Frequency**: Daily at 2 AM (low traffic)
- **Depth**: Max 2 levels from seed URL
- **Rate limit**: 1 req/sec per domain (respectful)
- **Deduplication**: SHA256 hash of content
- **Storage**: Raw HTML → PostgreSQL, Processed text → Qdrant

### Content Processing Pipeline
```
Raw HTML → Clean (BeautifulSoup) → Extract text → 
Chunk (512 tokens) → Embed → Store in Qdrant → 
Update metadata (crawled_at, freshness_score)
```

### Freshness Scoring
```python
def calculate_freshness(crawled_at):
    days_old = (now() - crawled_at).days
    if days_old < 7:
        return 1.0
    elif days_old < 30:
        return 0.8
    elif days_old < 90:
        return 0.5
    else:
        return 0.2  # Stale, consider re-crawl
```

### Cleanup Strategy
- **Weekly**: Remove duplicates (same content_hash)
- **Monthly**: Archive sources with freshness < 0.3
- **Quarterly**: Manual review of top 100 cited sources

---

## 7. LLM PROMPTING STRATEGY

### System Prompt Template
```
You are an expert tutor for {course_name} at {college_name}.

Your role:
- Teach concepts clearly with examples
- Ask probing questions to check understanding
- Adapt to student's pace and confusion signals
- Cite sources for all factual claims using [1], [2] format

Student context:
- Current topic: {current_topic}
- Mastery level: {mastery_level}/1.0
- Recent confusion: {confusion_signals}
- Learning style: {learning_style}

Retrieved knowledge:
{rag_context}

Rules:
- Be concise (max 200 words per response)
- Use analogies and real-world examples
- If student seems confused (asks same thing twice), simplify
- Always cite sources for updated tech info
- Don't make up information - say "I don't know" if unsure
```

### Context Window Management
- **Model**: Llama 3.1 8B (128k context, but use 8k for speed)
- **Allocation**:
  - System prompt: ~500 tokens
  - RAG context: ~2500 tokens (5 chunks × 500)
  - Conversation history: ~3000 tokens (last 6 turns)
  - Student state: ~200 tokens
  - Generation buffer: ~1800 tokens
  - **Total**: ~8000 tokens

### Conversation History Compression
```python
def compress_history(messages, max_tokens=3000):
    # Keep first message (context setting)
    # Keep last 6 messages (recent context)
    # Summarize middle if > max_tokens
    if total_tokens(messages) > max_tokens:
        summary = llm.summarize(messages[1:-6])
        return [messages[0], summary] + messages[-6:]
    return messages
```

---

## 8. SCALING STRATEGY FOR 100K STUDENTS

### Capacity Planning

**Assumptions**:
- 10% daily active users = 10,000 students/day
- Avg 5 messages per session
- Avg session length: 15 minutes
- Peak hours: 6 PM - 10 PM (4 hours)

**Load Calculation**:
- Peak concurrent users: ~2,000 students
- Messages per second: (10,000 × 5) / (4 × 3600) ≈ 3.5 msg/sec
- With 10x safety margin: **35 msg/sec**

### Hardware Requirements

**LLM Server** (GPU):
- 2× NVIDIA A100 (40GB) or 4× RTX 4090 (24GB)
- vLLM with batching: ~50 req/sec @ 200 tokens/req
- Fallback: 4× A40 (48GB) - cheaper, slightly slower

**Web Servers** (CPU):
- 4× servers (16 cores, 64GB RAM each)
- FastAPI handles ~1000 req/sec per server
- Total: 4000 req/sec (way over 35 needed)

**PostgreSQL**:
- 1× primary (32 cores, 128GB RAM, NVMe SSD)
- 2× read replicas (for analytics queries)
- Connection pooling: pgBouncer (max 500 connections)

**Qdrant**:
- 1× server (16 cores, 64GB RAM, NVMe SSD)
- 1M vectors @ 384 dims ≈ 1.5GB RAM
- Can handle 1000 queries/sec

**Redis**:
- 1× server (8 cores, 32GB RAM)
- Session cache + rate limiting

### Horizontal Scaling Plan
```
Phase 1 (0-20k students):
- 1 web server, 1 LLM GPU, 1 DB, 1 Qdrant

Phase 2 (20k-50k):
- 2 web servers, 2 LLM GPUs, 1 DB + 1 replica, 1 Qdrant

Phase 3 (50k-100k):
- 4 web servers, 4 LLM GPUs, 1 DB + 2 replicas, 2 Qdrant (sharded)

Phase 4 (100k+):
- Add load balancer geo-distribution (if multi-campus)
- Shard Qdrant by course (CS, Math, Physics collections)
```

### Cost Estimate (One-Time + Annual)
- **Hardware**: $80k-120k (GPUs are expensive)
- **Servers**: Use existing college infrastructure
- **Bandwidth**: Negligible (LAN-based)
- **Maintenance**: 2 FTE engineers
- **Total**: ~$150k first year, ~$100k/year after


---

## 9. DEPLOYMENT PLAN

### Phase 1: Pilot (Month 1-2)
**Scope**: 100 students, 1 course (e.g., CS101)
**Goal**: Validate core functionality, gather feedback

**Steps**:
1. Deploy on single server (CPU inference with Ollama)
2. Load syllabus for CS101
3. Recruit 100 volunteer students
4. Monitor: response quality, latency, bugs
5. Iterate on prompts and RAG retrieval

**Success Metrics**:
- 70%+ student satisfaction
- <5 sec response time
- <5% error rate

### Phase 2: Expansion (Month 3-4)
**Scope**: 1,000 students, 5 courses
**Goal**: Test scaling, add GPU inference

**Steps**:
1. Migrate to vLLM with GPU
2. Add 4 more courses (Math, Physics, etc.)
3. Deploy read replica for DB
4. Enable web crawler (limited domains)
5. Add monitoring dashboards

**Success Metrics**:
- 2,000+ sessions/day
- <3 sec response time
- 80%+ satisfaction

### Phase 3: Production (Month 5-6)
**Scope**: 10,000 students, 20 courses
**Goal**: Full production deployment

**Steps**:
1. Scale to 2 web servers, 2 GPUs
2. Enable full web crawler
3. Add admin dashboard for faculty
4. Implement rate limiting (10 msg/min per student)
5. Launch marketing campaign

### Phase 4: Scale (Month 7-12)
**Scope**: 100,000 students, all courses
**Goal**: College-wide adoption

**Steps**:
1. Scale to 4 web servers, 4 GPUs
2. Shard Qdrant by department
3. Add analytics for faculty (student progress reports)
4. Integrate with college LMS (Moodle/Canvas)
5. Train faculty on admin tools

---

## 10. RISKS & MITIGATION

### Technical Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| LLM hallucinations | High | High | RAG grounding, citation requirement, human review |
| GPU downtime | High | Medium | Fallback to CPU inference (slower), queue requests |
| Vector DB corruption | Medium | Low | Daily backups, separate staging environment |
| Crawler gets blocked | Low | Medium | Respect robots.txt, rate limiting, rotate user agents |
| DB connection exhaustion | High | Medium | Connection pooling (pgBouncer), read replicas |
| Prompt injection attacks | High | Medium | Input sanitization, output filtering, rate limiting |

### Operational Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Students abuse system (spam) | Medium | High | Rate limiting (10 msg/min), session timeouts |
| Outdated syllabus content | Medium | Medium | Manual review quarterly, faculty feedback loop |
| Privacy concerns (chat logs) | High | Low | Anonymize data, clear retention policy (90 days) |
| Faculty resistance | Medium | High | Pilot with early adopters, show student outcomes |
| Maintenance burden | High | Medium | Good documentation, automated monitoring, 2 FTE |

### Failure Modes

**LLM Server Down**:
- Symptom: 503 errors on chat endpoint
- Detection: Health check fails (every 30 sec)
- Response: Fallback to CPU inference OR show "System busy, try again"
- Recovery: Auto-restart service, alert on-call engineer

**Database Overload**:
- Symptom: Slow queries (>1 sec)
- Detection: Prometheus alert on p95 latency
- Response: Enable read replicas, cache hot queries in Redis
- Recovery: Scale DB vertically, optimize slow queries

**Bad RAG Results**:
- Symptom: Irrelevant context retrieved
- Detection: Low student satisfaction scores, manual review
- Response: Tune retrieval parameters, re-embed with better model
- Recovery: A/B test new retrieval logic

---

## 11. STEP-BY-STEP BUILD ROADMAP

### Week 1-2: Foundation
- [ ] Set up development environment (Docker Compose)
- [ ] Initialize PostgreSQL with schema
- [ ] Deploy Qdrant locally
- [ ] Set up FastAPI skeleton
- [ ] Implement basic auth (student ID login)

### Week 3-4: LLM Integration
- [ ] Deploy Ollama with Llama 3.1 8B
- [ ] Build LLM service wrapper
- [ ] Implement prompt templates
- [ ] Test basic Q&A (no RAG yet)
- [ ] Add conversation history storage

### Week 5-6: RAG Pipeline
- [ ] Implement embedding service (sentence-transformers)
- [ ] Build chunking logic (512 tokens)
- [ ] Load sample syllabus into Qdrant
- [ ] Implement retrieval logic
- [ ] Test RAG-enhanced responses

### Week 7-8: Student State & Progress
- [ ] Build state management service
- [ ] Implement progress tracking
- [ ] Add mastery level calculation
- [ ] Build student dashboard (simple UI)
- [ ] Test with 10 internal users

### Week 9-10: Web Crawler
- [ ] Set up Scrapy project
- [ ] Implement deduplication logic
- [ ] Build content processing pipeline
- [ ] Schedule daily crawls (Celery)
- [ ] Test with 5 whitelisted domains

### Week 11-12: Pilot Preparation
- [ ] Build admin dashboard (faculty view)
- [ ] Add monitoring (Prometheus + Grafana)
- [ ] Implement rate limiting
- [ ] Write user documentation
- [ ] Deploy to staging server

### Week 13-14: Pilot Launch
- [ ] Recruit 100 students
- [ ] Load CS101 syllabus
- [ ] Monitor daily, fix bugs
- [ ] Gather feedback (surveys)
- [ ] Iterate on prompts

### Week 15-16: GPU Migration
- [ ] Set up vLLM with GPU
- [ ] Benchmark vs Ollama
- [ ] Migrate production traffic
- [ ] Optimize batching parameters
- [ ] Load test (1000 concurrent users)

### Week 17-20: Scale to 1000 Students
- [ ] Add 4 more courses
- [ ] Deploy read replica
- [ ] Enable full web crawler
- [ ] Add analytics dashboard
- [ ] Train faculty on admin tools

### Week 21-24: Production Hardening
- [ ] Security audit (input validation, SQL injection)
- [ ] Performance optimization (caching, query tuning)
- [ ] Disaster recovery plan (backups, failover)
- [ ] Write runbooks for common issues
- [ ] Prepare for 10k student launch

---

## 12. SUCCESS METRICS

### Student Metrics
- **Engagement**: 60%+ weekly active users
- **Satisfaction**: 4/5 average rating
- **Learning**: 20%+ improvement in test scores (vs control group)
- **Retention**: 70%+ return after first session

### System Metrics
- **Availability**: 99.5% uptime
- **Latency**: p95 < 3 seconds
- **Accuracy**: 90%+ correct answers (manual review sample)
- **Citations**: 80%+ responses include sources

### Business Metrics
- **Cost per student**: <$2/year (after hardware amortization)
- **Faculty adoption**: 50%+ recommend to students
- **Scalability**: Handle 10x load without major refactor

---

## 13. TRADEOFFS & DECISIONS

### Why Modular Monolith?
**Pros**: Simpler deployment, easier debugging, shared code
**Cons**: Harder to scale individual components
**Decision**: Start monolith, extract services if needed (YAGNI principle)

### Why Llama 3.1 8B?
**Pros**: Fast, fits in 24GB, good quality, open license
**Cons**: Not as smart as 70B models
**Decision**: 8B is "good enough" for tutoring, speed matters more

### Why Qdrant over Pinecone?
**Pros**: Self-hosted, no vendor lock-in, cheaper
**Cons**: More ops burden
**Decision**: College wants full control, no cloud dependencies

### Why Daily Crawls?
**Pros**: Fresh content, up-to-date tech info
**Cons**: Bandwidth, storage, processing cost
**Decision**: Tech moves fast, students expect current info

### Why PostgreSQL over MongoDB?
**Pros**: ACID guarantees, college IT knows it, mature
**Cons**: Less flexible schema
**Decision**: Relational data (students, courses) fits SQL model

---

## FINAL NOTES

This is a **realistic, deployable architecture** for a college with:
- Limited budget (no cloud APIs)
- Existing IT infrastructure
- 100k students
- Need for reliability over cutting-edge features

**Key Philosophy**: 
- Simple beats complex
- Boring technology wins
- Measure everything
- Iterate based on real usage

**Next Steps**:
1. Get buy-in from college IT and faculty
2. Secure hardware budget ($150k)
3. Hire 2 engineers (or train existing staff)
4. Start with Week 1 of roadmap
5. Launch pilot in 3 months

Good luck! 🚀
