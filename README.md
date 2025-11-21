# Tasker System

A scalable, distributed task management system built with FastAPI, Celery, RabbitMQ, PostgreSQL, and Redis. This system allows you to submit tasks asynchronously and retrieve their results, with built-in persistence, caching, and horizontal scalability.

## Project Structure

```
seemplicity-home-assignment/
├── app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── models.py                 # SQLAlchemy database models
│   ├── schemas.py                # Pydantic request/response schemas
│   ├── database.py               # Database connection and session management
│   ├── cache.py                  # Redis caching utilities
│   ├── utils.py                  # Validation utilities
│   ├── task_config.py            # Task configuration and supported tasks
│   ├── api/                      # API routes
│   │   ├── __init__.py
│   │   └── routes.py             # FastAPI route handlers
│   ├── managers/                 # Business logic managers
│   │   ├── __init__.py
│   │   ├── task_creation_manager.py    # Task creation and submission logic
│   │   ├── task_output_manager.py      # Task output retrieval with caching
│   │   ├── tasks_manager.py            # Core task CRUD operations
│   │   └── task_executions/            # Task execution logic (separated from Celery tasks)
│   │       ├── __init__.py
│   │       ├── sum_tasks_manager.py
│   │       ├── string_reverse_tasks_manager.py
│   │       └── chatgpt_tasks_manager.py
│   └── tasks/                    # Celery task definitions
│       ├── __init__.py
│       ├── celery_app.py         # Celery application configuration
│       ├── sum_task.py           # Sum task Celery task
│       ├── reverse_task.py       # Reverse task Celery task
│       └── chatgpt_task.py       # ChatGPT task Celery task
├── docker/                       # Docker configuration files
│   ├── Dockerfile.api            # API service Dockerfile
│   └── Dockerfile.worker         # Worker service Dockerfile
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py               # Pytest configuration and fixtures
│   ├── helpers.py                # Test helper functions
│   └── test_tasks.py             # Task execution tests
├── docker-compose.yml            # Docker Compose orchestration
├── init_db.py                    # Database initialization script
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Architecture Overview

The system consists of five main components:

1. **FastAPI Application** (`api` service): Handles HTTP requests and task submission
2. **Celery Workers** (`worker` service): Executes tasks asynchronously in the background
3. **RabbitMQ**: Message broker that manages the task queue
4. **PostgreSQL**: Persistent storage for task metadata and outputs
5. **Redis**: In-memory cache for frequently accessed task outputs

### Architecture Diagram

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│  FastAPI    │─────▶│  RabbitMQ    │─────▶│   Celery    │
│   (API)     │      │  (Broker)    │      │  (Workers)  │
└──────┬──────┘      └──────────────┘      └──────┬──────┘
       │                                            │
       │                                            │
       ▼                                            ▼
┌─────────────┐                            ┌─────────────┐
│ PostgreSQL  │                            │   Redis     │
│ (Database)  │                            │   (Cache)   │
└─────────────┘                            └─────────────┘
```

## Features

- **Asynchronous Task Execution**: Submit tasks and receive immediate response with UUID
- **Task Persistence**: All tasks are stored in PostgreSQL with status tracking
- **Dual-Layer Caching**: 
  - Output caching: Frequently accessed task outputs are cached in Redis by UUID
  - Input caching: Prevents duplicate tasks by caching task UUIDs based on input parameters
- **Scalability**: Multiple worker instances can be spawned for horizontal scaling
- **Decoupled Architecture**: API and workers operate independently via message broker
- **Manager Pattern**: Clean separation of concerns with specialized managers for different responsibilities
- **Three Task Types**:
  - `sum_task`: Sum two numbers
  - `chatgpt_task`: Query ChatGPT API
  - `reverse_task`: Reverse a string (custom task)

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- OpenAI API key (for ChatGPT task)

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd seemplicity-home-assignment
```

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and set your OpenAI API key:

```env
OPENAI_API_KEY=your_actual_api_key_here
```

**Note**: The `.env` file is gitignored for security. Never commit API keys to version control.

### 3. Start Services

Start all services using Docker Compose:

```bash
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- Redis (port 6379)
- RabbitMQ (port 5672, management UI on 15672)
- FastAPI API (port 8000)
- Celery Worker

### 4. Verify Services

Check that all services are running:

```bash
docker-compose ps
```

Check API health:

```bash
curl http://localhost:8000/health
```

### 5. Access Services

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## API Endpoints

### 1. Run Task

Submit a new task for execution.

**Endpoint**: `POST /run-task`

**Request Body**:
```json
{
  "task_name": "sum_task",
  "task_parameters": {
    "num1": 10,
    "num2": 20
  }
}
```

**Response**:
```json
{
  "task_uuid": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/run-task \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "sum_task",
    "task_parameters": {"num1": 10, "num2": 20}
  }'
```

### 2. Get Task Output

Retrieve the output of a completed task.

**Endpoint**: `GET /get-task-output?task_uuid=<uuid>`

**Response**:
```json
{
  "task_output": {
    "result": 30,
    "num1": 10,
    "num2": 20
  },
  "status": "COMPLETED",
  "created_at": "2024-01-01T12:00:00",
  "updated_at": "2024-01-01T12:00:01"
}
```

**Example**:
```bash
curl http://localhost:8000/get-task-output?task_uuid=550e8400-e29b-41d4-a716-446655440000
```

## Supported Tasks

### 1. Sum Task

Sums two numbers.

**Task Name**: `sum_task`

**Parameters**:
- `num1` (float): First number
- `num2` (float): Second number

**Example**:
```bash
curl -X POST http://localhost:8000/run-task \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "sum_task",
    "task_parameters": {"num1": 5.5, "num2": 3.2}
  }'
```


### 2. Reverse Task

Reverses a string.

**Task Name**: `reverse_task`

**Parameters**:
- `text` (string): Text to reverse

**Example**:
```bash
curl -X POST http://localhost:8000/run-task \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "reverse_task",
    "task_parameters": {"text": "Hello World"}
  }'
```


### 3. ChatGPT Task

Queries ChatGPT API.

**Task Name**: `chatgpt_task`

**Parameters**:
- `query` (string): Question or prompt for ChatGPT

**Example**:
```bash
curl --location 'http://localhost:8000/run-task' \
--header 'Content-Type: application/json' \
--data '{
    "task_name": "chatgpt_task",
    "task_parameters": {
        "query": "what is Python?"
    }
    
}'
```

## Task Status Flow

Tasks progress through the following states:

1. **PENDING**: Task created and queued
2. **PROCESSING**: Worker is executing the task
3. **COMPLETED**: Task finished successfully
4. **FAILED**: Task encountered an error

## Development

### Local Development Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables (copy from `.env.example`)

3. Start dependencies (PostgreSQL, Redis, RabbitMQ):
```bash
docker-compose up -d postgres redis rabbitmq
```

4. Run migrations (create tables):
```python
from app.database import engine, Base
Base.metadata.create_all(bind=engine)
```

5. Start API server:
```bash
uvicorn app.main:app --reload
```

6. Start Celery worker (in separate terminal):
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

### Running Tests

```bash
# Make sure test database is running
pytest tests/
```

## Docker Compose Configuration

The `docker-compose.yml` file orchestrates all services:

- **postgres**: Database service with persistent volume
- **redis**: Cache service
- **rabbitmq**: Message broker with management UI
- **api**: FastAPI application
- **worker**: Celery worker service

### Scaling Workers

To scale the number of worker instances:

```bash
docker-compose up -d --scale worker=3
```

This starts 3 worker instances for better throughput.

## Environment Variables

Key environment variables (configured in `.env`):

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `RABBITMQ_URL`: RabbitMQ connection string
- `OPENAI_API_KEY`: OpenAI API key for ChatGPT tasks
- `CELERY_BROKER_URL`: Celery broker URL
- `CELERY_RESULT_BACKEND`: Celery result backend URL
- `CACHE_TTL`: Cache time-to-live in seconds (default: 3600)

## Design Decisions

### 1. Task Status Tracking

Four-state model (PENDING → PROCESSING → COMPLETED/FAILED) provides clear visibility into task lifecycle and helps with debugging and monitoring.

### 2. Caching Strategy

The system implements a dual-layer caching approach:

**Output-based caching**:
- Cache successful task outputs by task UUID
- Cache on read: When retrieving task output, check cache first
- Cache on write: When task completes, store result in cache
- TTL-based expiration: Cached entries expire after configured time

**Input-based caching**:
- Cache task UUID by input hash (task_name + task_parameters)
- Prevents duplicate task creation: If same input exists, return existing task UUID
- Reduces redundant computation and database writes
- Hash-based lookup ensures consistent caching regardless of parameter order

### 3. Manager Pattern

Business logic is organized into specialized managers for separation of concerns:

- **Task Creation Manager**: Handles task creation, input caching checks, and Celery submission
- **Task Output Manager**: Manages output retrieval with caching and status validation
- **Tasks Manager**: Core CRUD operations for task entities
- **Task Execution Managers**: Pure execution logic separated from Celery task definitions (in `task_executions/`)

This pattern improves testability, maintainability, and allows for easier extension of functionality.

### 4. Separation of Execution Logic

Task execution logic is separated from Celery task definitions:
- Celery tasks (`app/tasks/`) handle task lifecycle, database updates, and caching
- Execution managers (`app/managers/task_executions/`) contain pure business logic
- This separation makes execution logic easier to test and reuse

### 5. Error Handling

Failed tasks store error messages in the database, allowing clients to understand what went wrong. The API returns appropriate HTTP status codes:
- 200: Task completed successfully
- 202: Task still processing
- 400: Task failed or invalid request
- 404: Task not found

Graceful degradation: Cache and Celery connection failures are logged but don't crash the API, ensuring high availability.

### 6. Scalability

- Horizontal scaling: Multiple worker instances can process tasks in parallel
- Queue-based distribution: RabbitMQ distributes tasks across available workers
- Stateless API: API service can also be scaled horizontally
- Input caching reduces load by preventing duplicate task execution

### 7. Decoupling

- API service only submits tasks to queue
- Workers operate independently and can be restarted without affecting API
- Message broker ensures reliable task delivery
- Task submission uses `send_task()` to avoid importing Celery tasks, preventing circular dependencies

### 8. API Key Management

- `.env` file for local development (gitignored)
- `.env.example` as template
- Docker Compose `env_file` directive for containerized deployment
- Environment variables can be overridden per environment

### 9. CORS Support

CORS middleware is configured to allow cross-origin requests, enabling frontend applications to interact with the API from different domains.

### 10. Test Mode

The system supports a `TESTING` environment variable that:
- Skips database table creation during app initialization
- Bypasses Redis caching
- Executes tasks synchronously instead of via Celery
- Enables isolated unit and integration testing

## Monitoring

### RabbitMQ Management UI

Access at http://localhost:15672 (guest/guest) to:
- Monitor queue lengths
- View message rates
- Check worker connections

### Database Queries

Query task statuses directly:

```sql
SELECT uuid, task_name, status, created_at, updated_at 
FROM tasks 
ORDER BY created_at DESC;
```

## Troubleshooting

### Services not starting

Check logs:
```bash
docker-compose logs
```

### Database connection errors

Ensure PostgreSQL is healthy:
```bash
docker-compose ps postgres
```

### Tasks not executing

1. Check worker logs: `docker-compose logs worker`
2. Verify RabbitMQ connection: `docker-compose logs rabbitmq`
3. Check queue in RabbitMQ management UI

### Cache not working

Verify Redis connection:
```bash
docker-compose exec redis redis-cli ping
```

## License

This project is part of a home assignment.

