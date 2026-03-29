# Mini-RAG: Asynchronous Question Answering System

A robust, production-ready Retrieval-Augmented Generation (RAG) implementation using **FastAPI**, **Celery**, and **Qdrant**. This system processes documents into vector embeddings and provides an intelligent interface for searching and answering questions based on the uploaded data.

---

## 🏗️ Architecture

The system follows a distributed architecture designed for scalability and reliability.

```mermaid
graph TD
    User([User]) <--> Nginx[Nginx Reverse Proxy]
    Nginx <--> FastAPI[FastAPI Backend]
    
    subgraph "Asynchronous Processing"
        FastAPI -->|Enqueue Tasks| RMQ[RabbitMQ Broker]
        RMQ --> Worker[Celery Worker]
        RMQ --> Beat[Celery Beat Scheduler]
        Worker -->|Store Results| Redis[Redis Backend]
    end

    subgraph "Data Storage"
        Worker & FastAPI -->|Metadata & Vectors| Postgres[(PostgreSQL + pgvector)]
        Worker & FastAPI -->|Vector Search| Qdrant[(Qdrant Vector DB)]
    end

    subgraph "Monitoring"
        Flower[Flower Dashboard] -.-> RMQ
        Prometheus[Prometheus] --> FastAPI & Worker & Postgres & RMQ
        Grafana[Grafana Dashboard] --> Prometheus
    end
```

---

## ✨ Key Features

- **🚀 Hybrid Backend:** Built with FastAPI for high-performance API handling and Celery for intensive background processing.
- **📄 Document Processing:** Automated chunking and indexing of project files via asynchronous tasks.
- **🔍 Advanced Search:** High-speed vector search powered by **Qdrant** and secondary metadata indexing in **pgvector**.
- **🤖 RAG-Powered QA:** Intelligent answer generation using state-of-the-art LLMs (OpenAI, Cohere support).
- **📈 Monitoring Stack:** Integrated observability with Prometheus for metrics, Grafana for visualization, and Flower for task management.
- **🛠️ Extensible Design:** Provider-factory pattern for LLMs and Vector Databases, making it easy to swap backends.

---

## 🛠️ Tech Stack

- **Framework:** FastAPI
- **Task Queue:** Celery, RabbitMQ (Broker), Redis (Result Backend)
- **Databases:** PostgreSQL 17 (pgvector 0.8.0), Qdrant v1.13.6
- **Monitoring:** Prometheus, Grafana, Flower, Node Exporter, Postgres Exporter
- **Infrastructure:** Docker Compose, Nginx

---

## 🚀 Quick Start

### Prerequisites
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/)
- Git

### Deployment with Docker

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ibrahimboudagga/rag-app.git
   cd rag-app
   ```

2. **Configure Environment:**
   Copy the example environment files and update them with your API keys (e.g., OpenAI API Key).
   ```bash
   # Add your configuration in docker/env/
   ```

3. **Start the application:**
   ```bash
   docker-compose -f docker/docker_compose.yml up -d
   ```

4. **Access the services:**
   - **FastAPI Documentation:** `http://localhost/docs` (via Nginx) or `http://localhost:8000/docs`
   - **Flower (Task Monitoring):** `http://localhost:5555`
   - **Grafana (Monitoring):** `http://localhost:3000`
   - **Prometheus:** `http://localhost:9090`
   - **RabbitMQ Management:** `http://localhost:15672`

---

## ⚙️ Environment Configuration

The application is highly configurable via environment variables located in `docker/env/`. Key variables include:

| Variable | Description |
|----------|-------------|
| `GENERATION_BACKEND` | LLM provider for answer generation (e.g., `openai`). |
| `EMBEDDING_BACKEND` | Provider for vector embeddings. |
| `VECTOR_DB_BACKEND` | Targeted vector database (default: `qdrant`). |
| `POSTGRES_PASSWORD` | Secure password for the PostgreSQL instance. |
| `CELERY_BROKER_URL` | Connection string for RabbitMQ. |

---

## 📂 Project Structure

- `src/`: Main Python application code.
  - `routes/`: API endpoint definitions (NLP, Data).
  - `tasks/`: Celery background tasks (Data Indexing, File Processing).
  - `controllers/`: Core business logic.
  - `models/`: Database schemas (PostgreSQL and application models).
  - `stores/`: Abstraction layers for LLM and Vector DB providers.
- `docker/`: Dockerfiles and environment configurations.
- `prometheus/`: Configuration for monitoring metrics.
- `nginx/`: Reverse proxy configuration.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.