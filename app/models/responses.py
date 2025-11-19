"""Response models for API endpoints"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from .compliance import ComplianceResult


class GenerateResponse(BaseModel):
    """Response model for content generation"""
    content: str = Field(..., description="Generated content")
    compliance: ComplianceResult = Field(..., description="Compliance check results")
    metadata: Dict[str, Any] = Field(..., description="Generation metadata")
    request_id: Optional[str] = Field(default=None, description="Request ID")


class HealthResponse(BaseModel):
    """Response model for health checks"""
    status: str = Field(..., description="Overall health status")
    timestamp: float = Field(..., description="Health check timestamp")
    services: Dict[str, bool] = Field(..., description="Service health status")
    version: str = Field(..., description="API version")
    dependencies: Optional[Dict[str, bool]] = Field(default=None, description="Dependency status")