# E-Commerce Microservices

A containerized e-commerce application built from independently deployable Python APIs and a React frontend. The platform covers customer accounts, orders, inventory, payments, notifications, shipping, and an AI-powered support assistant. MySQL stores service data, Kafka supports event-driven communication, and Grafana/Loki provide a local observability stack.

> **Project status:** This repository is an application/demo project, not a turnkey production commerce platform. Review the security and deployment notes before exposing it to a network.

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [Services and ports](#services-and-ports)
- [Technology stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Run locally with Docker Compose](#run-locally-with-docker-compose)
- [Configuration](#configuration)
- [Useful URLs](#useful-urls)
- [API overview](#api-overview)
- [Data and migrations](#data-and-migrations)
- [Development](#development)
- [Tests](#tests)
- [CI/CD and deployment](#cicd-and-deployment)
- [Observability](#observability)
- [Troubleshooting](#troubleshooting)
- [Security notes](#security-notes)
- [Repository layout](#repository-layout)

## Features

- Customer registration, login, and customer profile management.
- Order creation and order-status management.
- Inventory management, including stock adjustments.
- Payment records and payment status management.
- Customer notifications, including unread notification queries.
- Shipment creation, tracking, and validated shipment-status transitions.
- A support assistant using retrieval-augmented generation (RAG) over Markdown policy and FAQ content. The AI service includes document ingestion, retrieval/reranking components, and evaluation utilities.
- A React dashboard for commerce operations and service health.
- Docker Compose profiles for development, production image deployment, and testing.

## Architecture

```text
                         +----------------------+
                         | React frontend       |
                         +----------+-----------+
                                    |
            +-----------------------+------------------------+
            |         |          |         |          |      |
      Order API  Inventory API Customer API Payment API Shipping API
            |         |          |         |          |      |
            +--------------------------+---------------------+
                                       |
                              +--------+--------+
                              | MySQL 8         |
                              | service schemas |
                              +-----------------+

       Order / payment / shipping event workflows use Kafka
       AI support: frontend -> AI API -> retrieval + Gemini
       Logs: Docker -> Promtail -> Loki -> Grafana
```

Services run as separate containers and connect over the Compose network using service names. The API services use FastAPI and SQLAlchemy/Alembic; the frontend calls each API using its configured host and port.

## Services and ports

The development Compose overlay publishes these ports on the host. The base Compose file alone does not publish the application ports.

| Component | Host port | Purpose |
| --- | ---: | --- |
| Frontend | `3000` | React development server |
| Order service | `8000` | Orders and order status |
| Inventory service | `8001` | Products and stock |
| Customer service | `8002` | Customer profiles and authentication |
| Payment service | `8003` | Payment records |
| Notification service | `8004` | Customer notifications |
| Shipping service | `8005` | Shipments and tracking |
| Kafka UI | `8086` | Local Kafka cluster UI |
| AI service | `8007` | Support assistant and AI health check |
| MySQL | `3307` | Local database access |
| Kafka | `9092` | Local Kafka broker |
| ZooKeeper | `2181` | Kafka coordination |
| Loki | `3100` | Log aggregation API |
| Grafana | `3001` | Dashboards |

Containers use their internal service ports (typically `8000` for each API). Host ports above come from `docker-compose.dev.yml`; production mappings are in `docker-compose.prod.yml`.

## Technology stack

- **Frontend:** React 18, React Router, Nginx for the production image.
- **APIs:** Python, FastAPI, Uvicorn, SQLAlchemy, Alembic.
- **Persistence:** MySQL 8 with a database per service.
- **Messaging:** Apache Kafka with ZooKeeper.
- **AI:** LangChain, ChromaDB, Hugging Face sentence-transformers, BM25, and Google Gemini.
- **Containers:** Docker and Docker Compose.
- **Observability:** Promtail, Loki, Grafana.
- **CI/CD:** Jenkins pipeline, Docker Hub images, and a configured EC2 deployment target.

## Prerequisites

- Docker Desktop (or Docker Engine) with the Docker Compose v2 plugin.
- Git, if cloning the project.
- A Google Gemini API key to use AI-generated assistant answers.

Python and Node.js are needed only when running or testing components directly on the host rather than in containers.

## Run locally with Docker Compose

Run commands from the `ecommerce-microservices` directory.

1. Create a local development environment file named `.env.development`:

   ```dotenv
   REACT_APP_API_HOST=http://localhost
   REACT_APP_ENV=development
   JWT_SECRET_KEY=replace-with-a-long-random-development-secret
   GEMINI_API_KEY=replace-with-your-gemini-api-key
   ```

   The Gemini key is needed for AI answers. Keep real credentials out of source control; do not use development values in production.

2. Build and start the development stack:

   ```bash
   docker compose --env-file .env.development \
     -f docker-compose.yml \
     -f docker-compose.dev.yml \
     up -d --build
   ```

3. Check container status and follow logs:

   ```bash
   docker compose -f docker-compose.yml -f docker-compose.dev.yml ps
   docker compose -f docker-compose.yml -f docker-compose.dev.yml logs -f
   ```

4. Open the [frontend](http://localhost:3000), or visit one of the service docs listed in [Useful URLs](#useful-urls).

5. Stop the stack:

   ```bash
   docker compose -f docker-compose.yml -f docker-compose.dev.yml down
   ```

To delete persisted local databases, Kafka data, and Grafana data as well, use `down -v`. This permanently removes the named Compose volumes:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml down -v
```

The development overlay bind-mounts service source and enables the React development server and AI API reload mode. On first startup, image builds and AI model downloads can take several minutes.

## Configuration

Compose reads `${VARIABLE}` substitutions from the shell environment or an env file passed with `--env-file`. The development Compose file also loads `.env.development` into the customer service container.

| Variable | Used by | Notes |
| --- | --- | --- |
| `REACT_APP_API_HOST` | Frontend build/runtime configuration | Host portion of API URLs; use `http://localhost` for the local Compose development setup. |
| `REACT_APP_ENV` | Frontend | Build environment value. |
| `JWT_SECRET_KEY` | Customer service | Required to sign authentication tokens. Set a strong, unique value. |
| `GEMINI_API_KEY` | AI service | Required when generating answers with Gemini. |
| `DB_HOST`, `DB_PORT`, `DB_NAME` | API services | Compose supplies the MySQL host and each service's database name. |
| `DB_USER`, `DB_PASSWORD` | API services | Database credentials; configure secure values for any non-local deployment. |

The repository does not include a root `.env.development` template. Create it locally as shown above and do not commit secrets. Docker Compose may warn when an interpolated variable is unset.

## Useful URLs

| Resource | URL |
| --- | --- |
| Frontend | <http://localhost:3000> |
| Order API docs | <http://localhost:8000/docs> |
| Inventory API docs | <http://localhost:8001/docs> |
| Customer API docs | <http://localhost:8002/docs> |
| Payment API docs | <http://localhost:8003/docs> |
| Notification API docs | <http://localhost:8004/docs> |
| Shipping API docs | <http://localhost:8005/docs> |
| AI API docs | <http://localhost:8007/docs> |
| Kafka UI | <http://localhost:8086> |
| Grafana | <http://localhost:3001> |

FastAPI services expose OpenAPI documentation at `/docs` and ReDoc at `/redoc`. Health routes are available at `/api/health` for the services configured with the shared API router; the AI service also exposes `/api/health`.

## API overview

Commerce APIs are mounted under `/api`. The interactive API documentation for each running service is the source of truth for request schemas and response formats.

| Service | Main routes |
| --- | --- |
| Orders | `GET/POST /api/orders`; `GET/PUT/DELETE /api/orders/{order_id}`; `POST /api/orders/{order_id}/status` |
| Inventory | `GET/POST /api/inventory`; `GET/PUT/DELETE /api/inventory/{item_id}`; `POST /api/inventory/{item_id}/decrease` |
| Customers | `GET/POST /api/customers`; `GET/PUT/DELETE /api/customers/{customer_id}`; `GET /api/customers/email/{email}` |
| Authentication | `POST /api/auth/register`; `POST /api/auth/login` |
| Payments | `GET/POST /api/payments`; `GET/PUT/DELETE /api/payments/{payment_id}`; `GET /api/payments/order/{order_id}` |
| Notifications | `GET/POST /api/notifications`; `GET/PUT/DELETE /api/notifications/{notification_id}`; customer and unread-notification queries |
| Shipping | `GET/POST /api/shipments`; `GET /api/shipments/{shipment_id}`; `PATCH /api/shipments/{shipment_id}/status`; order shipment queries |
| AI assistant | `POST /api/ai/ask` with a JSON `question`; `GET /api/health` |

## Data and migrations

`init.sql` creates the databases `order_db`, `inventory_db`, `customer_db`, `payment_db`, `notification_db`, and `shipping_db`. Each API has its own Alembic migration configuration. The service Docker entrypoints wait for MySQL and apply migrations before starting the API.

The local Compose stack persists MySQL, Kafka/ZooKeeper, and Grafana data in named volumes. The AI service persists its ChromaDB data under `ai-service/data/chroma`.

## Development

### Run a Python API directly

From an individual service directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API also needs a reachable MySQL instance and the service's database settings (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`). Use the service's `entrypoint.sh`/Docker setup when you need its migration startup behavior.

### Run the frontend directly

From `frontend`:

```bash
npm ci
npm start
```

Set `REACT_APP_API_HOST` before starting the development server so the browser can reach the APIs. For APIs published on the local host, use `http://localhost`.

### Update AI knowledge

Policy and FAQ documents are stored as Markdown in `ai-service/knowledge/`. The AI service ingests these files on startup and watches for file changes while running in the development Compose configuration. ChromaDB data is persisted under `ai-service/data/chroma`.

## Tests

Python test suites are maintained per service. With each service's dependencies and test database configured, run the relevant suite from that service's directory:

```bash
pytest
```

The repository includes service tests under `customer-service/tests`, `inventory-service/tests`, `order-service/tests`, `payment-service/tests`, and `shipping-service/tests`. The frontend defines its test runner as `npm test` (`frontend` directory). `docker-compose.test.yml` defines a separate test stack; inspect its service setup and database state before using it alongside the development stack, since some container names and host ports overlap.

## CI/CD and deployment

The root `Jenkinsfile` defines a pipeline that builds Docker images, authenticates to Docker Hub using Jenkins credentials, pushes the order, inventory, customer, payment, notification, shipping, and frontend images, then connects to a configured EC2 host to pull and start the production Compose stack. The pipeline does not currently push the AI service image. Jenkins credentials and the remote host/repository must be configured in the Jenkins environment for that pipeline to run.

The Compose files are layered:

- **Development:** `docker-compose.yml` + `docker-compose.dev.yml`
- **Production:** `docker-compose.yml` + `docker-compose.prod.yml`
- **Jenkins service:** `docker-compose.jenkins.yml` (can be combined with the base file)
- **Test stack:** `docker-compose.test.yml`

Production deployment commands in the repository are:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml pull
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

These deployment files reflect the current project setup and require environment-specific hardening before use outside a controlled environment. See [Security notes](#security-notes).

## Observability

The base Compose file defines Promtail to collect Docker container logs and send them to Loki, with Grafana available for visualization. In development, Grafana is published at `http://localhost:3001` and Loki at `http://localhost:3100`. Check `docker-compose.yml` and `promtail-config.yml` for the current log pipeline configuration.

For service-level logs:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml logs -f order-service
```

Replace `order-service` with the Compose service name of interest.

## Troubleshooting

- **Compose cannot find `.env.development`:** Create the file in the project root as shown in [Run locally with Docker Compose](#run-locally-with-docker-compose).
- **Frontend calls the wrong host:** `REACT_APP_API_HOST` is embedded into the frontend build. Use `http://localhost` locally and rebuild after changing it.
- **API cannot connect to MySQL:** Confirm MySQL is healthy, check the service logs and database environment, and allow time for initial database setup and migrations.
- **AI assistant fails to answer:** Confirm `GEMINI_API_KEY` is available to the AI container and check `docker compose logs -f ai-service`. Initial model downloads can take time.
- **Port is already allocated:** Stop the process using the host port or edit the corresponding host mapping in the Compose overlay.
- **Containers are running but endpoints fail:** Check `docker compose ps`, inspect the relevant service logs, and try its `/docs` and health endpoint.
- **Need a clean local database:** `docker compose ... down -v` removes named volumes and all persisted local data; use this only when a reset is intended.

## Security notes

- The checked-in Compose configuration contains development-oriented database defaults, and the base frontend build includes a fixed API host. Treat these as local/demo configuration, not production settings.
- Provide strong, unique database and JWT secrets through deployment secrets or a protected environment file. Do not commit credentials, private keys, or `.env` files.
- Restrict API, database, Kafka, Kafka UI, Grafana, and Loki ports at the host/network boundary. Publish only what clients need.
- Use TLS, controlled CORS origins, authenticated/authorized application access, monitored dependencies, backups, and secret rotation before exposing the system publicly.
- The AI service sends user questions to the configured external Gemini API. Consider data handling and provider terms before sending real customer information.
- `docker compose down -v` permanently deletes persisted data.

## Repository layout

```text
ecommerce-microservices/
├── ai-service/                 # RAG API, evaluation code, and knowledge Markdown
├── common_logging/             # Shared Python logging configuration
├── customer-service/           # Customer profiles and authentication API
├── deploy/                     # Service deployment artifacts
├── docs/                       # Project documentation
├── frontend/                   # React application
├── infrastructure/             # Infrastructure-related configuration
├── inventory-service/          # Inventory API
├── jenkins/                    # Jenkins container image
├── nginx/                      # Nginx configuration
├── notification-service/       # Notifications API
├── order-service/              # Orders API
├── payment-service/            # Payments API
├── shipping-service/           # Shipping API
├── docker-compose*.yml         # Base and environment-specific stacks
├── init.sql                    # MySQL database initialization
├── Jenkinsfile                 # Build, publish, and deployment pipeline
└── README.md
```
