"""Response formatting utilities"""

from typing import Any, Dict, Optional
import json
from datetime import datetime


def format_response_data(data: Any, format_type: str = "json") -> Any:
    """Format response data based on type"""
    
    if format_type == "json":
        return format_json_response(data)
    elif format_type == "text":
        return format_text_response(data)
    else:
        return data


def format_json_response(data: Any) -> Dict[str, Any]:
    """Format data as JSON response"""
    
    if isinstance(data, dict):
        return {
            "success": True,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
    else:
        return {
            "success": True,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }


def format_text_response(data: Any) -> str:
    """Format data as text response"""
    
    if isinstance(data, str):
        return data
    elif isinstance(data, dict):
        return json.dumps(data, indent=2)
    else:
        return str(data)


def format_error_response(error: str, code: Optional[str] = None) -> Dict[str, Any]:
    """Format error response"""
    
    response = {
        "success": False,
        "error": error,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if code:
        response["error_code"] = code
    
    return response


def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to maximum length"""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."