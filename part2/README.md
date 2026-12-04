# Lab Queue Application

A file-based queue service implemented with Python, Docker, Docker Compose, and Nginx.

## Features
- HTTP API for joining and leaving the queue
- FIFO queue management
- Input validation
- File-based persistent storage
- Cross-platform file locking
- Atomic file replacement
- Docker containerization
- Docker Compose deployment
- Nginx reverse proxy and load balancing

## Requirements
- Python 3.12 or later
- Docker
- Docker Compose

## Install Dependencies

```bash
python -m pip install -r part2/requirements.txt
python -m pip install -r part2/requirements-dev.txt
```

## Run Tests

```bash
python -m pytest -c part2/pytest.ini part2/tests -v
```

## Build Docker Image

```bash
docker build -t lab-queue:latest ./part2
```

## Run with Docker Compose

Copy `part2/.env.example` to `part2/.env` and configure `APP_PORT` before starting the services:

```bash
docker compose --env-file ./part2/.env -f ./part2/docker-compose.yml up -d --build --scale app=3
```

Application URL: http://localhost:8000

## Stop Services

```bash
docker compose --env-file ./part2/.env -f ./part2/docker-compose.yml down
```

The named Docker volume is preserved when running docker compose down. Do not use -v if queue data must be retained.