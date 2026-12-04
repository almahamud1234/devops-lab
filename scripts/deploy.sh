#!/usr/bin/env bash
set -e

echo "1. Pulling latest image from GHCR..."
docker compose -f docker-compose.prod.yml pull

echo "2. Starting Reverse Proxy + Web App stack..."
docker compose -f docker-compose.prod.yml up -d

echo "3. Checking /health endpoint..."
sleep 2
curl -s http://localhost/health
