from fastapi import APIRouter, Depends, HTTPException, status, Request, UploadFile, File, Form
from typing import Dict, Any, Optional
import time

from app.core.auth import verify_token, TokenData
from app.core.exceptions import ComplianceError, LLMServiceError
from app.core.logging import get_logger
from app.models import GenerateRequest, GenerateResponse, HealthResponse
from app.models.upload import UploadRequest, UploadResponse, S3UploadRequest, FileUploadResponse
from app.services.llm_client import LLMClient
from app.services.rag import run_compliance_checks
from app.services.document_processor import document_processor
from app.core.database import get_db
from sqlalchemy.orm import Session

logger = get_logger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="Health Check")
async def health_check():
    """Comprehensive health check including dependent services"""
    
    # Check LLM service health
    llm_client = LLMClient()
    llm_healthy = await llm_client.health_check()
    
    services_health = {
        "llm_service": llm_healthy,
        "compliance_service": True,  # Always available
        "auth_service": True  # Basic auth always available
    }
    
    overall_status = "healthy" if all(services_health.values()) else "degraded"
    
    logger.info(
        "Health check performed",
        extra={"status": overall_status, "services": services_health}
    )
    
    return HealthResponse(
        status=overall_status,
        timestamp=time.time(),
        services=services_health,
        version="1.0.0",
        dependencies=services_health  # Add dependencies for backward compatibility
    )


@router.post("/generate/content", response_model=GenerateResponse, summary="Generate Content")
async def generate_content(
    request: Request,
    req: GenerateRequest,
    token_data: TokenData = Depends(verify_token)
):
    """Generate AI content with comprehensive compliance checking"""
    
    request_id = getattr(request.state, "request_id", None)
    start_time = time.time()
    
    logger.info(
        "Content generation started",
        extra={
            "request_id": request_id,
            "user_id": token_data.user_id,
            "prompt_length": len(req.prompt),
            "has_context": req.context is not None
        }
    )
    
    try:
        # Prepare generation context
        generation_context = {
            "max_tokens": req.max_tokens,
            "temperature": req.temperature,
            "user_id": token_data.user_id,
            "request_id": request_id
        }
        
        if req.context:
            generation_context.update(req.context)
        
        # Generate content using LLM
        llm_client = LLMClient()
        raw_content = await llm_client.generate(req.prompt, generation_context)
        
        # Prepare compliance context
        compliance_context = {
            "audience": req.audience.dict() if req.audience else {},
            "safety": req.safety.dict() if req.safety else {},
            "user_roles": token_data.roles,
            "request_id": request_id
        }
        
        # Run compliance checks
        compliance_result = run_compliance_checks(raw_content, compliance_context)
        
        # Handle compliance failures
        if not compliance_result.passed:
            logger.warning(
                "Content failed compliance checks",
                extra={
                    "request_id": request_id,
                    "violations": compliance_result.reasons,
                    "score": compliance_result.score
                }
            )
            raise ComplianceError(
                "Generated content failed compliance checks",
                compliance_result.reasons
            )
        
        # Prepare response metadata
        generation_time = time.time() - start_time
        metadata = {
            "generation_time": round(generation_time, 4),
            "prompt_tokens": len(req.prompt.split()),
            "content_tokens": len(raw_content.split()),
            "model_config": {
                "max_tokens": req.max_tokens,
                "temperature": req.temperature
            },
            "compliance_score": compliance_result.score
        }
        
        logger.info(
            "Content generation completed successfully",
            extra={
                "request_id": request_id,
                "generation_time": generation_time,
                "content_length": len(raw_content),
                "compliance_score": compliance_result.score
            }
        )
        
        return GenerateResponse(
            content=raw_content,
            compliance=compliance_result,
            metadata=metadata,
            request_id=request_id
        )
        
    except ComplianceError:
        raise  # Re-raise compliance errors as-is
    except LLMServiceError:
        raise  # Re-raise LLM service errors as-is
    except Exception as e:
        logger.error(
            "Content generation failed",
            extra={
                "request_id": request_id,
                "error": str(e),
                "generation_time": time.time() - start_time
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Content generation failed"
        )


@router.post("/upload/document", response_model=UploadResponse, summary="Upload Document")
async def upload_document(
    request: Request,
    req: UploadRequest,
    db: Session = Depends(get_db),
    token_data: TokenData = Depends(verify_token)
):
    """Upload and chunk document for RAG retrieval"""
    
    request_id = getattr(request.state, "request_id", None)
    
    logger.info(
        "Document upload started",
        extra={
            "request_id": request_id,
            "user_id": token_data.user_id,
            "source": req.source,
            "content_length": len(req.content)
        }
    )
    
    try:
        # Process document
        result = await document_processor.process_document_from_content(
            content=req.content,
            source=req.source,
            metadata=req.metadata or {},
            chunk_size=req.chunk_size,
            chunk_overlap=req.chunk_overlap,
            db=db
        )
        
        logger.info(
            "Document upload completed",
            extra={
                "request_id": request_id,
                "document_id": result["document_id"],
                "chunks_created": result["chunks_created"]
            }
        )
        
        return UploadResponse(
            success=True,
            document_id=result["document_id"],
            chunks_created=result["chunks_created"],
            message="Document uploaded and processed successfully",
            metadata=result
        )
        
    except Exception as e:
        logger.error(
            "Document upload failed",
            extra={
                "request_id": request_id,
                "error": str(e)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )


@router.post("/upload/s3-document", response_model=UploadResponse, summary="Process Document from S3")
async def upload_s3_document(
    request: Request,
    req: S3UploadRequest,
    db: Session = Depends(get_db),
    token_data: TokenData = Depends(verify_token)
):
    """Process document from S3 bucket for RAG retrieval"""
    
    request_id = getattr(request.state, "request_id", None)
    
    logger.info(
        "S3 document processing started",
        extra={
            "request_id": request_id,
            "user_id": token_data.user_id,
            "s3_key": req.s3_key,
            "source": req.source
        }
    )
    
    try:
        # Process document from S3
        result = await document_processor.process_document_from_s3(
            s3_key=req.s3_key,
            source=req.source,
            metadata=req.metadata or {},
            chunk_size=req.chunk_size,
            chunk_overlap=req.chunk_overlap,
            db=db
        )
        
        logger.info(
            "S3 document processing completed",
            extra={
                "request_id": request_id,
                "document_id": result["document_id"],
                "chunks_created": result["chunks_created"]
            }
        )
        
        return UploadResponse(
            success=True,
            document_id=result["document_id"],
            chunks_created=result["chunks_created"],
            message="S3 document processed successfully",
            metadata=result
        )
        
    except Exception as e:
        logger.error(
            "S3 document processing failed",
            extra={
                "request_id": request_id,
                "s3_key": req.s3_key,
                "error": str(e)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"S3 document processing failed: {str(e)}"
        )


@router.post("/upload/file", response_model=FileUploadResponse, summary="Upload and Process File")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    source: str = Form(...),
    chunk_size: Optional[int] = Form(512),
    chunk_overlap: Optional[int] = Form(50),
    save_to_s3: Optional[bool] = Form(False),
    db: Session = Depends(get_db),
    token_data: TokenData = Depends(verify_token)
):
    """Upload and process file for RAG retrieval"""
    
    request_id = getattr(request.state, "request_id", None)
    
    logger.info(
        "File upload started",
        extra={
            "request_id": request_id,
            "user_id": token_data.user_id,
            "file_name": file.filename,
            "content_type": file.content_type,
            "source": source
        }
    )
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Process uploaded file
        result = await document_processor.process_uploaded_file(
            file_content=file_content,
            filename=file.filename,
            content_type=file.content_type,
            source=source,
            metadata={"uploaded_by": token_data.user_id},
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            db=db,
            save_to_s3=save_to_s3
        )
        
        logger.info(
            "File upload completed",
            extra={
                "request_id": request_id,
                "document_id": result["document_id"],
                "chunks_created": result["chunks_created"],
                "file_name": file.filename
            }
        )
        
        return FileUploadResponse(
            success=True,
            document_id=result["document_id"],
            chunks_created=result["chunks_created"],
            message="File uploaded and processed successfully",
            metadata=result,
            s3_key=result.get("s3_key")
        )
        
    except Exception as e:
        logger.error(
            "File upload failed",
            extra={
                "request_id": request_id,
                "file_name": file.filename,
                "error": str(e)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File upload failed: {str(e)}"
        )


@router.get("/generate/status/{request_id}", summary="Get Generation Status")
async def get_generation_status(
    request_id: str,
    token_data: TokenData = Depends(verify_token)
):
    """Get the status of a content generation request (placeholder for async processing)"""
    
    # This would typically query a database or cache for request status
    # For now, return a simple response
    return {
        "request_id": request_id,
        "status": "completed",
        "message": "Status tracking not yet implemented"
    }