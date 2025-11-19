"""Authentication and authorization module"""

from typing import Optional, List
from pydantic import BaseModel
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


class TokenData(BaseModel):
    """Token data model"""
    user_id: str
    roles: List[str] = []
    permissions: List[str] = []


security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenData:
    """Verify JWT token and return token data"""
    
    # Basic token verification - replace with actual JWT validation
    token = credentials.credentials
    
    if not token or token == "invalid":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # For development, return mock token data
    # In production, decode and validate JWT token
    return TokenData(
        user_id="user123",
        roles=["user"],
        permissions=["read", "write"]
    )