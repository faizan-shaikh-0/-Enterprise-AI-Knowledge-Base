# Enterprise AI Knowledge Base

A local-first RAG application for securely uploading, indexing, searching, and asking questions about enterprise documents.

## 1. Project setup

Create the project structure:

```text
Enterprise_AI_Knowledge_Base/
├── infrastructure/
│   ├── docker-compose.yml
│   └── .env
├── backend-spring/
├── backend-python/
└── README.md
```

- `infrastructure/`: PostgreSQL, Redis, and Qdrant containers.
- `backend-spring/`: Main API, authentication, authorization, and application orchestration.
- `backend-python/`: AI services, document processing, embeddings, and RAG workflows.
- `README.md`: Setup instructions and project progress.

## 2. Prerequisites

Install these tools before starting:

- [Git](https://git-scm.com/): version control.
- [Java 21](https://adoptium.net/): Spring Boot runtime and build.
- [Docker Desktop](https://www.docker.com/products/docker-desktop/): local infrastructure containers.
- [Python 3](https://www.python.org/): FastAPI services.
- [Ollama](https://ollama.com/): local LLM runtime.
- [Maven](https://maven.apache.org/): optional if using the included Maven Wrapper.

Check installations:

```bash
git --version
java -version
docker --version
docker compose version
python3 --version
ollama --version
```

## 3. Install and verify the local LLM

Use Ollama to run a language model locally without a paid API key.

```bash
ollama pull qwen3:8b
ollama list
ollama serve
```

If Ollama is already running as a macOS application/service, do not start a second `ollama serve` process.

Verify the API and installed models:

```bash
curl http://localhost:11434/api/tags
```

Quick model test:

```bash
curl http://localhost:11434/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:8b",
    "messages": [
      {"role": "user", "content": "Explain RAG in simple terms."}
    ],
    "stream": false
  }'
```

Current primary model: `qwen3:8b`.

## 4. Start infrastructure with Docker

Run PostgreSQL, Redis, and Qdrant in containers; keep Ollama native on macOS.

Create `infrastructure/.env` with your own local credentials:

```dotenv
POSTGRES_DB=knowledge_base
POSTGRES_USER=knowledge_user
POSTGRES_PASSWORD=replace_with_a_strong_local_password
POSTGRES_PORT=5434

REDIS_PORT=6380

QDRANT_HTTP_PORT=6333
QDRANT_GRPC_PORT=6334
```

Do not commit `.env` or real credentials to Git. Add `.env` to `.gitignore`.

Configure `infrastructure/docker-compose.yml` to use these host-to-container ports:

| Service | Host port | Container port |
|---|---:|---:|
| PostgreSQL | 5434 | 5432 |
| Redis | 6380 | 6379 |
| Qdrant HTTP | 6333 | 6333 |
| Qdrant gRPC | 6334 | 6334 |

Important: PostgreSQL's container port is `5432`; map the host port `5434` to it. Redis is configured without authentication unless you explicitly enable a Redis password in Docker and configure the same password in Spring Boot.

Start the services:

```bash
cd infrastructure
docker compose up -d
docker compose ps
```

Check PostgreSQL:

```bash
docker exec knowledge-postgres pg_isready -U knowledge_user -d knowledge_base
```

Check Redis (when Redis has no password):

```bash
docker exec knowledge-redis redis-cli ping
```

Expected Redis response: `PONG`.

Check Qdrant:

```bash
curl http://localhost:6333/
```

Check service logs if a container is not healthy:

```bash
docker compose logs --tail=100 postgres redis qdrant
```

Stop these project containers without deleting their data:

```bash
docker compose stop
```

Do not use `docker compose down -v` for routine shutdown; `-v` deletes this Compose project's named volumes.

## 5. Create and configure the Spring Boot backend

Generate the project at [Spring Initializr](https://start.spring.io/) with Java 21 and Maven.

Recommended dependencies:

- Spring Web
- Spring Data JPA
- PostgreSQL Driver
- Spring Security
- Validation
- Spring Data Redis
- Spring Boot Actuator
- Lombok
- Spring Boot DevTools

Place the generated project in `backend-spring/`.

Use `src/main/resources/application.properties` for configuration:

```properties
spring.application.name=enterprise-knowledge-base
server.port=8080

spring.datasource.url=jdbc:postgresql://localhost:5434/knowledge_base
spring.datasource.username=knowledge_user
spring.datasource.password=${POSTGRES_PASSWORD}
spring.datasource.driver-class-name=org.postgresql.Driver

spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false

spring.data.redis.host=localhost
spring.data.redis.port=6380

management.endpoints.web.exposure.include=health,info
management.endpoint.health.show-details=always
```

If Redis authentication is enabled, also configure `spring.data.redis.password` using an environment variable. Do not add a Redis password property when the Redis server has no password.

Set the PostgreSQL password in the terminal before starting Spring Boot (use the same value as your local `.env`):

```bash
export POSTGRES_PASSWORD='your_local_password'
```

Run from `backend-spring/`:

```bash
./mvnw -version
./mvnw clean test
./mvnw spring-boot:run
```

Make sure Maven reports Java 21 or newer. IntelliJ's project SDK and run-configuration JRE should also use Java 21.

Check the application health:

```bash
curl http://localhost:8080/actuator/health
```

A healthy response should contain:

```json
{"status":"UP"}
```

The detailed response should show PostgreSQL (`db`) and Redis as `UP`.

## 6. Verify all local services

Run these checks after starting the infrastructure and Spring Boot:

```bash
# PostgreSQL
docker exec knowledge-postgres pg_isready -U knowledge_user -d knowledge_base

# Redis (no password)
docker exec knowledge-redis redis-cli ping

# Qdrant
curl http://localhost:6333/

# Ollama
curl http://localhost:11434/api/tags

# Spring Boot
curl http://localhost:8080/actuator/health
```

Expected state: PostgreSQL, Redis, Qdrant, Ollama, and Spring Boot are reachable.

## 7. Remaining Phase 0 tasks

Complete these in order before implementing the RAG workflow:

- [ ] Create the Git repository and commit the initial project structure.
- [ ] Finalize and save the system architecture diagram.
- [ ] Define roles: for example, `ADMIN`, `SPACE_OWNER`, and `MEMBER`.
- [ ] Define knowledge-space membership and document access rules.
- [ ] Decide maximum upload size, allowed file types, and document limits.
- [ ] Choose the embedding model and embedding provider.
- [ ] Create the Python FastAPI project skeleton.
- [ ] Define how Spring Boot communicates with FastAPI.
- [ ] Document environment variables and local startup instructions.

## 8. Planned application flow

1. A user signs in and receives access according to their role.
2. A user creates or joins a knowledge space.
3. A user uploads a document they are permitted to access.
4. The backend stores document metadata and sends processing work to the AI service.
5. The AI service extracts text, creates chunks, and generates embeddings.
6. Qdrant stores vectors; PostgreSQL stores document and permission metadata.
7. A user asks a question within an authorized knowledge space.
8. The system retrieves permitted relevant chunks and sends context to the local LLM.
9. The application returns an answer with source references.

## 9. Local service reference

| Service | Local address |
|---|---|
| Spring Boot API | `http://localhost:8080` |
| Spring Boot health | `http://localhost:8080/actuator/health` |
| PostgreSQL | `localhost:5434` |
| Redis | `localhost:6380` |
| Qdrant HTTP | `http://localhost:6333` |
| Qdrant gRPC | `localhost:6334` |
| Ollama API | `http://localhost:11434` |

## 10. Git safety

Add local secrets and generated files to `.gitignore`:

```gitignore
.env
.env.*
!.env.example

.DS_Store
.idea/
.vscode/

backend-spring/target/
backend-python/.venv/
backend-python/__pycache__/
**/*.pyc
```

Keep an `.env.example` containing placeholder values only; never commit real passwords or API keys.
