# AI tutor — self-hosted teaching system prototype

An experimental architecture for tutoring using local language models, retrieval, a FastAPI service, and supporting data services. The repository includes implementation and design documentation, plus separate language-model experiments.

## Start here

- [Architecture](ARCHITECTURE.md)
- [AI tutor implementation](ai-tutor/README.md)
- [Quick start](ai-tutor/QUICK_START.md)
- [Python dependencies](ai-tutor/requirements.txt)
- [Docker Compose](ai-tutor/docker-compose.yml)
- [LLM experiments](llm/README.md)

## Status and deployment

The detailed [original design notes](README_AI_TUTOR.md) describe intended scale and cost targets; those targets are not independently verified benchmark results. Run only in an isolated development environment with synthetic data and approved model resources. A full build, model evaluation, service integration, security review and load test are required before a campus rollout.

No public application link is verified. Do not publish student records, model credentials or training datasets. GitHub Pages cannot host the Python API or model services.
