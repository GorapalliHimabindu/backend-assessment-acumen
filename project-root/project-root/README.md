# Customer Data Pipeline

A data pipeline with 3 Docker services:
- **Flask Mock Server** (port 5000) — Serves customer data from JSON
- **FastAPI Pipeline Service** (port 8000) — Ingests data into PostgreSQL
- **PostgreSQL** (port 5432) — Stores customer records

## Prerequisites

- Docker Desktop (running)
- Docker Compose

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## How to Run

```bash
# Clone or unzip the project
cd project-root

# Start all 3 services
docker-compose up -d

# Check all services are running
docker-compose ps
```

## Testing the APIs

### Flask Mock Server (port 5000)

```bash
# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST001
```

### FastAPI Pipeline Service (port 8000)

```bash
# Ingest all data from Flask into PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# Get paginated customers from DB
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from DB
curl http://localhost:8000/api/customers/CUST001
```

### Interactive API Docs

Visit http://localhost:8000/docs for FastAPI Swagger UI.

## Stopping the Services

```bash
docker-compose down
```

## Data Flow

```
Flask Mock Server (JSON file)
        ↓
  POST /api/ingest
        ↓
FastAPI Pipeline Service
        ↓
    PostgreSQL DB
        ↓
  GET /api/customers
```
