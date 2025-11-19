"""RAG and compliance checking service"""

from typing import Dict, Any, List
from app.models.compliance import ComplianceResult
from app.core.logging import get_logger

logger = get_logger(__name__)


def run_compliance_checks(content: str, context: Dict[str, Any]) -> ComplianceResult:
    """Run compliance checks on generated content"""
    
    violations = []
    score = 1.0
    
    # Basic compliance checks
    if not content or len(content.strip()) == 0:
        violations.append("Empty content generated")
        score = 0.0
    
    # Check for inappropriate content (basic implementation)
    inappropriate_terms = ["inappropriate", "harmful", "offensive"]
    content_lower = content.lower()
    
    for term in inappropriate_terms:
        if term in content_lower:
            violations.append(f"Content contains inappropriate term: {term}")
            score -= 0.3
    
    # Check content length
    if len(content) > 10000:
        violations.append("Content exceeds maximum length")
        score -= 0.2
    
    # Ensure score is within bounds
    score = max(0.0, min(1.0, score))
    
    # Determine if checks passed
    safety_threshold = context.get("safety", {}).get("threshold", 0.8)
    passed = score >= safety_threshold and len(violations) == 0
    
    logger.info(
        "Compliance check completed",
        extra={
            "score": score,
            "passed": passed,
            "violations_count": len(violations)
        }
    )
    
    return ComplianceResult(
        passed=passed,
        score=score,
        reasons=violations,
        metadata={
            "threshold": safety_threshold,
            "content_length": len(content)
        }
    )