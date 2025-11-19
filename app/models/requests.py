"""Request models for API endpoints"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class AudienceConfig(BaseModel):
    """Audience configuration for content generation"""
    type: str = Field(default="general", description="Audience type")
    expertise_level: str = Field(default="intermediate", description="Expertise level")
    tone: Optional[str] = Field(default=None, description="Preferred tone")


class SafetyConfig(BaseModel):
    """Safety configuration for content generation"""
    level: str = Field(default="standard", description="Safety level")
    filters: Optional[list] = Field(default=None, description="Content filters")


class GenerateRequest(BaseModel):
    """Request model for content generation"""
    prompt: str = Field(..., description="Content generation prompt")
    max_tokens: int = Field(default=1000, ge=1, le=4000, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Generation temperature")
    audience: Optional[AudienceConfig] = Field(default=None, description="Audience configuration")
    safety: Optional[SafetyConfig] = Field(default=None, description="Safety configuration")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")