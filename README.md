# Customer Data Pipeline

A simple data pipeline built with 3 Docker services. Flask serves mock customer data, FastAPI ingests it into PostgreSQL.

```
Flask (port 5000) → FastAPI (port 8000) → PostgreSQL (port 5432)
```

## Prerequisites

- Docker Desktop (running)
- Docker Compose v2+

## Getting Started

```bash
# Build and start all services
docker compose up --build

# Verify all services are running
docker compose ps
```

## Services

| Service | Technology | Port |
|---|---|---|
| Mock Server | Flask | 5000 |
| Pipeline Service | FastAPI | 8000 |
| Database | PostgreSQL | 5432 |

## API Endpoints

**Flask Mock Server**

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check |
| `/api/customers` | GET | Paginated customer list |
| `/api/customers/{id}` | GET | Single customer |

**FastAPI Pipeline Service**

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check |
| `/api/ingest` | POST | Pull data from Flask and load into PostgreSQL |
| `/api/customers` | GET | Paginated customers from database |
| `/api/customers/{id}` | GET | Single customer from database |

FastAPI interactive docs: `http://localhost:8000/docs`

## Testing

```bash
# Health checks
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health

# Get customers from Flask
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Run the ingestion pipeline
curl -X POST http://localhost:8000/api/ingest

# Query the database
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl http://localhost:8000/api/customers/CUST-001
```

## Project Structure

```
├── docker-compose.yml
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── Dockerfile
    └── requirements.txt
```

## Notes

- Services start in order using Docker healthchecks — postgres first, then Flask, then FastAPI
- `/api/ingest` is idempotent, running it multiple times won't create duplicate records
- The ingestion service handles pagination automatically so it works regardless of dataset size
- PostgreSQL data persists across restarts via a named volume

## Stopping

```bash
docker compose down        # stop containers
docker compose down -v     # stop and wipe the database
```
