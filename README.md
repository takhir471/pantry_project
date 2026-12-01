# PantryWise — Production Deployment Guide

## Environment Variables (.env)
DATABASE_URL=postgresql://pantrywise:secret@db:5432/pantrywise_prod
JWT_SECRET_KEY=replace-with-64-char-random-secret
LLM_API_KEY=sk-your-server-side-key
ALLOWED_ORIGINS=https://app.pantrywise.io

## Quick Start with Docker
1. Copy .env.example to .env and set JWT_SECRET_KEY and LLM_API_KEY.
2. Run migrations: docker compose run --rm api alembic upgrade head
3. Launch stack: docker compose up -d
4. Run automated test suite: docker compose run --rm api pytest