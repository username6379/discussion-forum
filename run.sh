#!/bin/bash

sleep 10
echo "Running database migrations..."
poetry run alembic upgrade head

if [ $? -eq 0 ]; then
    echo "Migrations successful. Starting Uvicorn..."
    poetry run uvicorn src.app:application --host 0.0.0.0 --port 8000
else
    echo "Migrations failed! Server not started."
    exit 1
fi