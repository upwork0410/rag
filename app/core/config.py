from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional, List
import os
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "rag-content-api"
    APP_VERSION: str = "1.0.0"
    ENV: str = Field(default="development", description="Environment: development, staging, production")
    DEBUG: bool = Field(default=True, description="Debug mode")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    # Server
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")
    WORKERS: int = Field(default=1, description="Number of worker processes")
    
    # Security
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", description="Secret key for encryption")
    AUTH_JWKS_URL: Optional[str] = Field(default=None, description="JWKS URL for JWT validation")
    AUTH_AUDIENCE: Optional[str] = Field(default=None, description="JWT audience")
    AUTH_ISSUER: Optional[str] = Field(default=None, description="JWT issuer")
    CORS_ORIGINS: str = Field(default="*", description="CORS allowed origins")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, description="Max requests per window")
    RATE_LIMIT_WINDOW: int = Field(default=3600, description="Rate limit window in seconds")
    
    # LLM Service
    INTERNAL_LLM_URL: str = Field(default="http://localhost:5000/api/v1/generate", description="Internal LLM service URL")
    INTERNAL_LLM_TOKEN: Optional[str] = Field(default="dev-token-123", description="Internal LLM service token")
    LLM_MODEL_NAME: str = Field(default="llm-model", description="LLM model name")
    LLM_TIMEOUT: int = Field(default=30, description="LLM request timeout in seconds")
    LLM_MAX_RETRIES: int = Field(default=3, description="Max LLM request retries")
    
    # RAG and Embedding Configuration
    EMBEDDING_MODEL_NAME: str = Field(default="sentence-transformers/all-MiniLM-L6-v2", description="Embedding model name")
    CHUNK_SIZE: int = Field(default=512, description="Text chunk size for RAG")
    CHUNK_OVERLAP: int = Field(default=50, description="Text chunk overlap")
    
    # PGVector Database Configuration
    PGVECTOR_URL: str = Field(default="postgresql://user:password@localhost:5432/rag_content", description="PGVector database URL")
    PGVECTOR_HOST: str = Field(default="localhost", description="PostgreSQL host")
    PGVECTOR_PORT: int = Field(default=5432, description="PostgreSQL port")
    PGVECTOR_DATABASE: str = Field(default="rag_content", description="PostgreSQL database name")
    PGVECTOR_USER: str = Field(default="user", description="PostgreSQL user")
    PGVECTOR_PASSWORD: str = Field(default="password", description="PostgreSQL password")
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None, description="AWS access key")
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None, description="AWS secret key")
    AWS_REGION: str = Field(default="us-east-1", description="AWS region")
    AWS_S3_BUCKET: Optional[str] = Field(default=None, description="S3 bucket for data storage")
    AWS_RDS_ENDPOINT: Optional[str] = Field(default=None, description="AWS RDS endpoint")
    AWS_RDS_PORT: int = Field(default=5432, description="AWS RDS port")
    
    # Compliance and Safety Configuration
    COMPLIANCE_ENABLED: bool = Field(default=True, description="Enable compliance checking")
    SAFETY_THRESHOLD: float = Field(default=0.8, description="Safety threshold for content filtering")
    CONTENT_FILTER_ENABLED: bool = Field(default=True, description="Enable content filtering")
    
    # Document Processing Configuration
    MAX_FILE_SIZE_MB: int = Field(default=50, description="Maximum file size in MB")
    SUPPORTED_FORMATS: str = Field(default="pdf,docx,xlsx,csv,txt,md", description="Supported file formats")
    AUTO_SAVE_TO_S3: bool = Field(default=False, description="Automatically save uploaded files to S3")
    DOCUMENT_RETENTION_DAYS: int = Field(default=30, description="Document retention period in days")
    
    @property
    def database_url(self) -> str:
        """Get database URL based on environment"""
        if self.AWS_RDS_ENDPOINT:
            return f"postgresql://{self.PGVECTOR_USER}:{self.PGVECTOR_PASSWORD}@{self.AWS_RDS_ENDPOINT}:{self.AWS_RDS_PORT}/{self.PGVECTOR_DATABASE}"
        return self.PGVECTOR_URL
    
    @property
    def s3_config(self) -> dict:
        """Get S3 configuration"""
        return {
            "access_key": self.AWS_ACCESS_KEY_ID,
            "secret_key": self.AWS_SECRET_ACCESS_KEY,
            "endpoint": None,
            "bucket": self.AWS_S3_BUCKET,
            "region": self.AWS_REGION
        }
    
    # Database
    DATABASE_URL: Optional[str] = Field(default=None, description="Database connection URL")
    
    # Cache
    REDIS_URL: Optional[str] = Field(default=None, description="Redis URL for caching")
    CACHE_TTL: int = Field(default=3600, description="Cache TTL in seconds")
    
    # Monitoring
    ENABLE_METRICS: bool = Field(default=True, description="Enable metrics collection")
    HEALTH_CHECK_INTERVAL: int = Field(default=30, description="Health check interval in seconds")
    
    @validator("ENV")
    def validate_env(cls, v):
        allowed_envs = ["development", "staging", "production"]
        if v not in allowed_envs:
            raise ValueError(f"ENV must be one of {allowed_envs}")
        return v
    
    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_levels:
            raise ValueError(f"LOG_LEVEL must be one of {allowed_levels}")
        return v.upper()
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list"""
        if isinstance(self.CORS_ORIGINS, str):
            if not self.CORS_ORIGINS.strip():
                return ["*"]
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        return ["*"]
    
    @property
    def supported_formats_list(self) -> List[str]:
        """Get supported formats as a list"""
        if isinstance(self.SUPPORTED_FORMATS, str):
            return [fmt.strip().lower() for fmt in self.SUPPORTED_FORMATS.split(",") if fmt.strip()]
        return ["pdf", "docx", "xlsx", "csv", "txt", "md"]
    
    @property
    def is_production(self) -> bool:
        return self.ENV == "production"
    
    @property
    def is_development(self) -> bool:
        return self.ENV == "development"
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get maximum file size in bytes"""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


settings = get_settings()