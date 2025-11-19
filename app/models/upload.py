"""Upload models for document processing"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum


class DocumentType(str, Enum):
    """Supported document types"""
    PDF = "pdf"
    DOCX = "docx"
    XLSX = "xlsx"
    CSV = "csv"
    TXT = "txt"
    MD = "md"


class ChunkData(BaseModel):
    """Document chunk data"""
    content: str = Field(..., description="Chunk content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Chunk metadata")


class UploadRequest(BaseModel):
    """Request model for document upload"""
    content: str = Field(..., description="Document content")
    source: str = Field(..., description="Document source identifier")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Document metadata")
    chunk_size: int = Field(default=512, ge=100, le=2000, description="Chunk size for processing")
    chunk_overlap: int = Field(default=50, ge=0, le=500, description="Chunk overlap")


class S3UploadRequest(BaseModel):
    """Request model for S3 document processing"""
    s3_key: str = Field(..., description="S3 object key")
    source: str = Field(..., description="Document source identifier")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Document metadata")
    chunk_size: int = Field(default=512, ge=100, le=2000, description="Chunk size for processing")
    chunk_overlap: int = Field(default=50, ge=0, le=500, description="Chunk overlap")


class UploadResponse(BaseModel):
    """Response model for document upload"""
    success: bool = Field(..., description="Upload success status")
    document_id: str = Field(..., description="Generated document ID")
    chunks_created: int = Field(..., description="Number of chunks created")
    message: str = Field(..., description="Response message")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class FileUploadResponse(UploadResponse):
    """Response model for file upload"""
    s3_key: Optional[str] = Field(default=None, description="S3 key if saved to S3")