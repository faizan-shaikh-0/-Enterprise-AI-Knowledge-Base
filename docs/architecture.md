
flowchart TD
    A["React Frontend"] -->|HTTPS / JWT| B["Spring Boot API"]

    B --> C["PostgreSQL"]
    B --> D["Redis"]
    B -->|Internal API| E["Python FastAPI"]

    E --> F["Embedding Model"]
    E --> G["Qdrant Vector DB"]
    E --> H["LLM Provider"]

    I["Document Upload"] --> J["Object Storage"]
    B --> J

    B --> K["Ingestion Job / Worker"]
    K --> E
    E --> G
    E --> C
