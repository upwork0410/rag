"""Custom exception classes"""

from typing import Optional, List, Dict, Any
from fastapi import HTTPException, status


class APIException(HTTPException):
    """Base API exception with additional context"""
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str,
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code
        self.context = context or {}


class ComplianceError(APIException):
    """Raised when content fails compliance checks"""
    
    def __init__(self, detail: str, violations: List[str]):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="COMPLIANCE_VIOLATION",
            context={"violations": violations}
        )


class LLMServiceError(APIException):
    """Raised when LLM service is unavailable or returns an error"""
    
    def __init__(self, detail: str, service_error: Optional[str] = None):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            error_code="LLM_SERVICE_ERROR",
            context={"service_error": service_error} if service_error else {}
        )


class DocumentProcessingError(APIException):
    """Raised when document processing fails"""
    
    def __init__(self, detail: str, processing_error: Optional[str] = None):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code="DOCUMENT_PROCESSING_ERROR",
            context={"processing_error": processing_error} if processing_error else {}
        )