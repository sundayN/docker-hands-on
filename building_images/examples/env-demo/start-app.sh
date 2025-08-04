#!/bin/bash

ENV=${1:-dev}

if [ "$ENV" = "dev" ]; then
  echo "Starting development environment..."
  export NODE_ENV=development
  docker compose -f docker-compose.practical.yml -f docker-compose.practical.dev.yml up -d
elif [ "$ENV" = "prod" ]; then
  echo "Starting production environment..."
  export NODE_ENV=production
  docker compose -f docker-compose.practical.yml -f docker-compose.practical.prod.yml up -d
else
  echo "Unknown environment: $ENV"
  echo "Usage: ./start-app.sh [dev|prod]"
  exit 1
fi
