# RAG Content API

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)

Production-ready AI-powered content generation API featuring RAG compliance layer and document processing capabilities.

## 🚀 Features

- **LLM Integration**: Optimized for self-hosted LLM service
- **RAG Compliance Layer**: Multi-layer content validation with embedding-based retrieval
- **Multi-Format Document Processing**: Support for PDF, Word, Excel, CSV, and text files
- **Intelligent Document Chunking**: Configurable text chunking with overlap for optimal RAG performance
- **PGVector Database**: High-performance vector similarity search with PostgreSQL
- **Professional Architecture**: Layered design with proper separation of concerns
- **Enhanced Security**: JWT authentication, rate limiting, input sanitization, CORS
- **Comprehensive Logging**: Structured JSON logging with request tracing
- **Content Safety**: Advanced compliance checking and ethical guidelines enforcement
- **Error Handling**: Detailed error responses with proper HTTP status codes
- **Health Monitoring**: Service health checks and dependency monitoring
- **Input Validation**: Robust request validation with Pydantic models

## 📋 Requirements

- Python 3.11+
- Poetry (dependency management)
- Docker (for deployment)
- LLM service
- Sentence Transformers (embedding model)
- PostgreSQL with pgvector extension
- AWS S3 (for document storage)
- Document processing libraries (PyPDF2, python-docx, openpyxl, pandas)

## 🛠️ Quick Start

### For New Developers

```bash
# Clone repository
git clone <repository-url>
cd rag_project

# Install dependencies
poetry install

# Copy environment configuration
cp .env.example .env

# Start development server
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Open API docs: http://localhost:8000/docs
```

### Docker Deployment

```bash
# Build image
docker build -t rag-content-api:latest .

# Run container
docker run -p 8000:8000 --env-file .env rag-content-api:latest
```

### Production Deployment

```bash
# Production server with multiple workers
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🏗️ Architecture

```
├── app/
│   ├── main.py              # FastAPI application with middleware
│   ├── api/v1/
│   │   └── endpoints.py     # API endpoints with validation
│   ├── core/
│   │   ├── config.py        # Configuration management
│   │   ├── auth.py          # JWT authentication & authorization
│   │   ├── database.py      # PGVector database connection
│   │   ├── exceptions.py    # Custom exception classes
│   │   ├── logging.py       # Structured logging setup
│   │   └── security.py      # Security utilities & rate limiting
│   ├── models/
│   │   ├── requests.py      # Request models
│   │   ├── responses.py     # Response models
│   │   ├── compliance.py    # Compliance models
│   │   ├── upload.py        # Document upload models
│   │   └── vector_store.py  # PGVector database models
│   ├── services/
│   │   ├── llm_client.py    # Enhanced LLM client with retries
│   │   ├── rag.py           # Compliance & content validation
│   │   ├── pgvector_rag.py  # PGVector RAG service
│   │   ├── document_processor.py # Document processing service
│   │   └── aws_service.py   # AWS S3 integration
│   └── utils/
│       ├── formatters.py    # Content formatters
│       └── validators.py    # Input validators
├── data/
│   └── local_storage/       # Local storage data
├── tests/
│   ├── unit/                # Unit tests
│   ├── integration/         # Integration tests
│   └── manual/              # Manual tests
├── deploy/k8s/              # Kubernetes deployment manifests
├── docs/                    # Documentation
├── scripts/                 # Utility scripts
└── logs/                    # Application logs
```

## 🔧 Configuration

The application uses environment variables for configuration. Copy `.env.example` to `.env` and customize:

### Core Settings
```env
ENV=development              # Environment: development, staging, production
LOG_LEVEL=INFO              # Logging level
SECRET_KEY=your-secret-key  # Encryption key (change in production!)
```

### Security Settings
```env
AUTH_JWKS_URL=              # JWT validation endpoint
RATE_LIMIT_REQUESTS=100     # Requests per hour per client
CORS_ORIGINS=*              # Allowed CORS origins
```

### LLM Service
```env
INTERNAL_LLM_URL=http://localhost:5000/api/v1/generate
INTERNAL_LLM_TOKEN=your-token
LLM_MODEL_NAME=your-model
LLM_TIMEOUT=30              # Request timeout in seconds
LLM_MAX_RETRIES=3           # Maximum retry attempts
```

### RAG and Embedding Configuration
```env
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=512
CHUNK_OVERLAP=50
COMPLIANCE_ENABLED=true
SAFETY_THRESHOLD=0.8
```

### PGVector Database Configuration
```env
PGVECTOR_URL=postgresql://user:password@localhost:5432/rag_content
PGVECTOR_HOST=localhost
PGVECTOR_PORT=5432
PGVECTOR_DATABASE=rag_content
PGVECTOR_USER=user
PGVECTOR_PASSWORD=password
```

### AWS Configuration
```env
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
AWS_S3_BUCKET=your-s3-bucket
```

## 📡 API Endpoints

### Health & Status
- `GET /` - Service information
- `GET /health` - Detailed health check
- `GET /api/v1/health` - API health with dependency status

### Content Generation
- `POST /api/v1/generate/content` - Generate AI content with compliance
- `GET /api/v1/generate/status/{request_id}` - Check generation status

### Document Management
- `POST /api/v1/upload/document` - Upload text content for RAG processing
- `POST /api/v1/upload/file` - Upload files for RAG processing

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Rate Limiting**: Prevent API abuse with configurable limits
- **Input Sanitization**: Automatic cleaning of potentially dangerous input
- **CORS Protection**: Configurable cross-origin resource sharing
- **Request Validation**: Comprehensive input validation with detailed errors
- **Content Safety**: Multi-layer compliance and safety checking

## 🧪 Testing

```bash
# Run all tests
poetry run pytest

# Run specific test types
poetry run pytest tests/unit/
poetry run pytest tests/integration/

# Run with coverage report
poetry run pytest --cov=app
```

## 📊 Monitoring & Observability

- **Structured Logging**: JSON-formatted logs with request tracing
- **Health Checks**: Comprehensive service and dependency monitoring
- **Request Metrics**: Processing time and request ID tracking
- **Error Tracking**: Detailed error logging with context

## 🚀 Deployment

### Local Development
```bash
# Install dependencies
poetry install

# Copy environment configuration
cp .env.example .env

# Start development server
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API Documentation

Once running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🐛 Troubleshooting

### Common Issues

**403 Forbidden on content generation**
```bash
# Ensure you include Authorization header
curl -H "Authorization: Bearer your-token" ...
```

**LLM Service Unavailable**
- Check `INTERNAL_LLM_URL` configuration
- Verify LLM service is running
- Check network connectivity

**Rate Limit Exceeded**
- Adjust `RATE_LIMIT_REQUESTS` in configuration
- Implement proper client-side rate limiting

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation in `/docs`
- Review the API documentation at `/docs` endpoint