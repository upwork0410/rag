"""Compliance models"""

from pydantic import BaseModel, Field
from typing import List, Optional


class ComplianceResult(BaseModel):
    """Result of compliance checking"""
    passed: bool = Field(..., description="Whether compliance checks passed")
    score: float = Field(..., ge=0.0, le=1.0, description="Compliance score")
    reasons: List[str] = Field(default_factory=list, description="Reasons for compliance failure")
    metadata: Optional[dict] = Field(default=None, description="Additional compliance metadata")