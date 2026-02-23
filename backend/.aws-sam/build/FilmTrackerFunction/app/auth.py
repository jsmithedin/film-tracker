"""
JWT claims helper (API Gateway authorizer handles actual auth).
"""
from typing import Dict, Optional, Any


def get_user_id_from_claims(event: Dict[str, Any]) -> Optional[str]:
    """
    Extract user ID from JWT claims in the event.
    API Gateway JWT authorizer populates requestContext.authorizer.jwt.claims
    """
    try:
        claims = event.get('requestContext', {}).get('authorizer', {}).get('jwt', {}).get('claims', {})
        # Cognito typically uses 'sub' for user ID
        return claims.get('sub') or claims.get('cognito:username')
    except Exception:
        return None


def get_user_email_from_claims(event: Dict[str, Any]) -> Optional[str]:
    """Extract user email from JWT claims."""
    try:
        claims = event.get('requestContext', {}).get('authorizer', {}).get('jwt', {}).get('claims', {})
        return claims.get('email')
    except Exception:
        return None


def get_all_claims(event: Dict[str, Any]) -> Dict[str, Any]:
    """Get all JWT claims from the event."""
    try:
        return event.get('requestContext', {}).get('authorizer', {}).get('jwt', {}).get('claims', {})
    except Exception:
        return {}
