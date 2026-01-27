#!/bin/bash
# Setup script for AI Tutor

set -e

echo "=== AI Tutor Setup ==="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker and Docker Compose are installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Database
DATABASE_URL=postgresql://tutor_admin:change_me_in_production@postgres:5432/ai_tutor

# Redis
REDIS_URL=redis://redis:6379/0

# Qdrant
QDRANT_URL=http://qdrant:6333

# LLM
LLM_URL=http://ollama:11434
LLM_MODEL=llama3.1:8b

# Celery
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# Security (CHANGE THIS IN PRODUCTION!)
SECRET_KEY=$(openssl rand -hex 32)

# App
DEBUG=false
EOF
    echo "✓ Created .env file"
else
    echo "✓ .env file already exists"
fi

# Create data directory
mkdir -p data
echo "✓ Created data directory"

# Create init.sql for PostgreSQL
mkdir -p scripts
cat > scripts/init.sql << 'EOF'
-- Initialize PostgreSQL database
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE ai_tutor TO tutor_admin;
EOF
echo "✓ Created database initialization script"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Start services: docker-compose up -d"
echo "2. Wait for services to start (30-60 seconds)"
echo "3. Pull LLM model: docker exec ai-tutor-llm ollama pull llama3.1:8b"
echo "4. Initialize database: docker exec ai-tutor-app python scripts/init_db.py"
echo "5. Load sample syllabus: docker exec ai-tutor-app python scripts/load_syllabus.py --course CS101 --file data/sample.txt"
echo "6. Access application: http://localhost:8000"
echo ""
