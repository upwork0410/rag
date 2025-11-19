"""Document processing service"""

import uuid
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.core.logging import get_logger

logger = get_logger(__name__)


class DocumentProcessor:
    """Service for processing documents and creating chunks"""
    
    async def process_document_from_content(
        self,
        content: str,
        source: str,
        metadata: Dict[str, Any],
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        db: Session = None
    ) -> Dict[str, Any]:
        """Process document from content string"""
        
        document_id = str(uuid.uuid4())
        
        # Create chunks from content
        chunks = self._create_chunks(content, chunk_size, chunk_overlap)
        
        logger.info(
            "Document processed from content",
            extra={
                "document_id": document_id,
                "source": source,
                "chunks_created": len(chunks),
                "content_length": len(content)
            }
        )
        
        return {
            "document_id": document_id,
            "chunks_created": len(chunks),
            "source": source,
            "metadata": metadata
        }
    
    async def process_document_from_s3(
        self,
        s3_key: str,
        source: str,
        metadata: Dict[str, Any],
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        db: Session = None
    ) -> Dict[str, Any]:
        """Process document from S3"""
        
        document_id = str(uuid.uuid4())
        
        # Placeholder for S3 document processing
        # In a real implementation, you would:
        # 1. Download file from S3
        # 2. Extract text content based on file type
        # 3. Create chunks
        
        logger.info(
            "Document processed from S3",
            extra={
                "document_id": document_id,
                "s3_key": s3_key,
                "source": source
            }
        )
        
        return {
            "document_id": document_id,
            "chunks_created": 1,  # Placeholder
            "source": source,
            "s3_key": s3_key,
            "metadata": metadata
        }
    
    async def process_uploaded_file(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        source: str,
        metadata: Dict[str, Any],
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        db: Session = None,
        save_to_s3: bool = False
    ) -> Dict[str, Any]:
        """Process uploaded file"""
        
        document_id = str(uuid.uuid4())
        
        # Extract text content based on file type
        text_content = self._extract_text_from_file(file_content, filename, content_type)
        
        # Create chunks
        chunks = self._create_chunks(text_content, chunk_size, chunk_overlap)
        
        result = {
            "document_id": document_id,
            "chunks_created": len(chunks),
            "source": source,
            "filename": filename,
            "metadata": metadata
        }
        
        if save_to_s3:
            # Placeholder for S3 upload
            s3_key = f"documents/{document_id}/{filename}"
            result["s3_key"] = s3_key
        
        logger.info(
            "File processed",
            extra={
                "document_id": document_id,
                "filename": filename,
                "chunks_created": len(chunks),
                "content_type": content_type
            }
        )
        
        return result
    
    def _create_chunks(self, content: str, chunk_size: int, chunk_overlap: int) -> list:
        """Create text chunks from content"""
        
        if not content:
            return []
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = start + chunk_size
            chunk = content[start:end]
            
            if chunk.strip():
                chunks.append({
                    "content": chunk,
                    "start_index": start,
                    "end_index": end
                })
            
            start = end - chunk_overlap
            
            if start >= len(content):
                break
        
        return chunks
    
    def _extract_text_from_file(self, file_content: bytes, filename: str, content_type: str) -> str:
        """Extract text content from uploaded file"""
        
        # Basic text extraction - in production, use proper libraries
        # like PyPDF2, python-docx, openpyxl, etc.
        
        if content_type == "text/plain" or filename.endswith(".txt"):
            return file_content.decode("utf-8", errors="ignore")
        
        # For other file types, return placeholder
        # In production, implement proper extraction for each type
        return f"Content extracted from {filename} ({content_type})"


# Global instance
document_processor = DocumentProcessor()