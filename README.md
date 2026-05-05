# Customer Data Pipeline

A 3-service Docker data pipeline: **Flask Mock Server → FastAPI Ingestion → PostgreSQL**.

## Architecture

```
Flask (port 5000) → FastAPI (port 8000) → PostgreSQL (port 5432)
```

| Service          | Technology | Port |
|------------------|------------|------|
| Mock Server      | Flask      | 5000 |
| Pipeline Service | FastAPI    | 8000 |
| Database         | PostgreSQL | 5432 |

## Prerequisites

- Docker Desktop (running)
- Docker Compose v2+

## Quick Start

```bash
# Clone / enter the project directory
cd project-root

# Build and start all services
docker-compose up -d --build

# Verify all services are running
docker-compose ps
```

## API Reference

### Flask Mock Server (port 5000)

| Endpoint                    | Method | Description            |
|-----------------------------|--------|------------------------|
| `/api/health`               | GET    | Health check           |
| `/api/customers`            | GET    | Paginated customer list |
| `/api/customers/{id}`       | GET    | Single customer        |

**Query params for list:** `page` (default 1), `limit` (default 10)

### FastAPI Pipeline Service (port 8000)

| Endpoint                    | Method | Description                    |
|-----------------------------|--------|--------------------------------|
| `/api/health`               | GET    | Health check                   |
| `/api/ingest`               | POST   | Ingest all Flask data into DB  |
| `/api/customers`            | GET    | Paginated results from DB      |
| `/api/customers/{id}`       | GET    | Single customer from DB        |

Interactive docs available at: `http://localhost:8000/docs`

## Testing

```bash
# Health checks
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health

# Flask: get first 5 customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Flask: get single customer
curl http://localhost:5000/api/customers/CUST-001

# Ingest all data from Flask → PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# FastAPI: paginated customers from DB
curl "http://localhost:8000/api/customers?page=1&limit=5"

# FastAPI: single customer from DB
curl http://localhost:8000/api/customers/CUST-001
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py               # Flask application
│   ├── data/
│   │   └── customers.json   # 22 customer records
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py              # FastAPI application
    ├── database.py          # SQLAlchemy engine + session
    ├── models/
    │   └── customer.py      # Customer ORM model
    ├── services/
    │   └── ingestion.py     # Fetch + upsert pipeline logic
    ├── Dockerfile
    └── requirements.txt
```

## Design Decisions

- **Healthchecks with `depends_on` conditions** ensure services start in the correct order (PostgreSQL → Flask → FastAPI).
- **Upsert logic** uses PostgreSQL's `ON CONFLICT DO UPDATE` via SQLAlchemy's `insert().on_conflict_do_update()`, so re-running `/api/ingest` is idempotent.
- **Auto-pagination** in the ingestion service fetches all pages from Flask regardless of dataset size.
- **Named volume** (`postgres_data`) persists database state across container restarts.

## Stopping Services

```bash
docker-compose down          # stop and remove containers
docker-compose down -v       # also remove the postgres volume
```
