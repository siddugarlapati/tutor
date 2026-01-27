# Deployment Guide

## Quick Start (Development)

```bash
# 1. Setup
cd ai-tutor
./scripts/setup.sh

# 2. Start all services
docker-compose up -d

# 3. Wait for services (check logs)
docker-compose logs -f

# 4. Pull LLM model (this takes time - 4.7GB download)
docker exec ai-tutor-llm ollama pull llama3.1:8b

# 5. Initialize database
docker exec ai-tutor-app python scripts/init_db.py

# 6. Load sample syllabus
docker exec ai-tutor-app python scripts/load_syllabus.py \
  --course CS101 \
  --file data/sample_syllabus.txt \
  --topic "Course Overview"

# 7. Test the system
docker exec ai-tutor-app python scripts/test_system.py

# 8. Access application
open http://localhost:8000
```

## Production Deployment

### Hardware Requirements

**Minimum (Pilot - 100 students)**:
- 1× Server with NVIDIA GPU (24GB VRAM)
- 32GB RAM
- 500GB SSD
- 16 CPU cores

**Recommended (1000 students)**:
- 2× GPU servers (NVIDIA A40 or RTX 4090)
- 64GB RAM per server
- 1TB NVMe SSD
- 32 CPU cores total

**Full Scale (100k students)**:
- 4× GPU servers
- 128GB RAM per server
- 2TB NVMe SSD
- Load balancer

### Step 1: Server Setup

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install NVIDIA Container Toolkit (for GPU)
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Verify GPU access
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

### Step 2: Configure Environment

```bash
# Copy example env
cp .env.example .env

# Edit .env with production values
nano .env

# IMPORTANT: Change these values!
# - SECRET_KEY (use: openssl rand -hex 32)
# - Database passwords
# - LLM_URL (if using separate GPU server)
```

### Step 3: Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    restart: always
    environment:
      POSTGRES_DB: ai_tutor
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - /data/postgres:/var/lib/postgresql/data
    networks:
      - ai-tutor-net

  redis:
    image: redis:7-alpine
    restart: always
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - /data/redis:/data
    networks:
      - ai-tutor-net

  qdrant:
    image: qdrant/qdrant:latest
    restart: always
    volumes:
      - /data/qdrant:/qdrant/storage
    networks:
      - ai-tutor-net

  app:
    build: .
    restart: always
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: ${DATABASE_URL}
      REDIS_URL: ${REDIS_URL}
      QDRANT_URL: ${QDRANT_URL}
      LLM_URL: ${LLM_URL}
    depends_on:
      - postgres
      - redis
      - qdrant
    networks:
      - ai-tutor-net
    deploy:
      replicas: 2  # Run 2 instances

  worker:
    build: .
    restart: always
    command: celery -A workers.celery_app worker --loglevel=info
    environment:
      DATABASE_URL: ${DATABASE_URL}
      REDIS_URL: ${REDIS_URL}
    depends_on:
      - postgres
      - redis
    networks:
      - ai-tutor-net

  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - /etc/letsencrypt:/etc/letsencrypt
    depends_on:
      - app
    networks:
      - ai-tutor-net

networks:
  ai-tutor-net:
    driver: bridge
```

### Step 4: Setup NGINX Load Balancer

Create `nginx.conf`:

```nginx
upstream app_servers {
    least_conn;
    server app:8000;
}

server {
    listen 80;
    server_name tutor.college.edu;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tutor.college.edu;

    ssl_certificate /etc/letsencrypt/live/tutor.college.edu/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tutor.college.edu/privkey.pem;

    client_max_body_size 10M;

    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for LLM responses
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
    }

    location /metrics {
        deny all;  # Only allow from monitoring server
    }
}
```

### Step 5: Deploy

```bash
# Start production services
docker-compose -f docker-compose.prod.yml up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f

# Initialize database
docker-compose -f docker-compose.prod.yml exec app python scripts/init_db.py

# Load syllabi
for course in CS101 CS201 MATH101; do
    docker-compose -f docker-compose.prod.yml exec app \
        python scripts/load_syllabus.py \
        --course $course \
        --file data/${course}_syllabus.pdf
done
```

### Step 6: Monitoring Setup

```bash
# Install Prometheus
docker run -d \
  --name prometheus \
  -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus

# Install Grafana
docker run -d \
  --name grafana \
  -p 3000:3000 \
  grafana/grafana
```

Create `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ai-tutor'
    static_configs:
      - targets: ['app:9090']
```

### Step 7: Backup Strategy

```bash
# Database backup (daily cron job)
0 2 * * * docker exec ai-tutor-db pg_dump -U tutor_admin ai_tutor | gzip > /backups/db_$(date +\%Y\%m\%d).sql.gz

# Qdrant backup (weekly)
0 3 * * 0 tar -czf /backups/qdrant_$(date +\%Y\%m\%d).tar.gz /data/qdrant

# Cleanup old backups (keep 30 days)
0 4 * * * find /backups -name "*.gz" -mtime +30 -delete
```

## Scaling Guide

### Horizontal Scaling

**Add more web servers**:
```bash
docker-compose -f docker-compose.prod.yml up -d --scale app=4
```

**Add read replicas** (PostgreSQL):
```yaml
postgres-replica:
  image: postgres:15-alpine
  environment:
    POSTGRES_MASTER_SERVICE_HOST: postgres
    POSTGRES_REPLICATION_MODE: slave
```

**Shard Qdrant** (by department):
```python
# Create separate collections
qdrant.create_collection("cs_syllabus")
qdrant.create_collection("math_syllabus")
qdrant.create_collection("physics_syllabus")
```

### Vertical Scaling

**Increase resources**:
```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

## Troubleshooting

### LLM Server Not Responding
```bash
# Check GPU
nvidia-smi

# Restart Ollama
docker restart ai-tutor-llm

# Check logs
docker logs ai-tutor-llm
```

### Database Connection Issues
```bash
# Check connections
docker exec ai-tutor-db psql -U tutor_admin -d ai_tutor -c "SELECT count(*) FROM pg_stat_activity;"

# Reset connections
docker restart ai-tutor-app
```

### High Memory Usage
```bash
# Check memory
docker stats

# Clear Redis cache
docker exec ai-tutor-redis redis-cli FLUSHDB
```

## Security Checklist

- [ ] Change all default passwords
- [ ] Enable HTTPS with valid certificates
- [ ] Configure firewall (only ports 80, 443 open)
- [ ] Set up rate limiting
- [ ] Enable database encryption at rest
- [ ] Configure backup encryption
- [ ] Set up monitoring alerts
- [ ] Implement log rotation
- [ ] Regular security updates
- [ ] Penetration testing

## Maintenance

**Weekly**:
- Check disk space
- Review error logs
- Update freshness scores

**Monthly**:
- Update dependencies
- Review and optimize slow queries
- Clean up old sessions

**Quarterly**:
- Security audit
- Performance review
- Capacity planning
