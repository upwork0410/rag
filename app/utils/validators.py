"""Input validation utilities"""

from typing import Any, Dict, List
import re


def validate_request_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and sanitize request data"""
    
    validated_data = {}
    
    for key, value in data.items():
        if isinstance(value, str):
            # Basic string sanitization
            validated_data[key] = sanitize_string(value)
        elif isinstance(value, (int, float, bool)):
            validated_data[key] = value
        elif isinstance(value, dict):
            validated_data[key] = validate_request_data(value)
        elif isinstance(value, list):
            validated_data[key] = [
                validate_request_data(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            validated_data[key] = value
    
    return validated_data


def sanitize_string(text: str) -> str:
    """Sanitize string input"""
    
    if not isinstance(text, str):
        return str(text)
    
    # Remove potentially dangerous characters
    # This is a basic implementation - enhance based on your needs
    sanitized = re.sub(r'[<>"\']', '', text)
    
    # Limit length
    if len(sanitized) > 10000:
        sanitized = sanitized[:10000]
    
    return sanitized.strip()


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate URL format"""
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))