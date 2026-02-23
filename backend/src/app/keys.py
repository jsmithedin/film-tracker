"""
DynamoDB key generation utilities for single-table design.
"""
from app.config import USER_PK


def user_pk() -> str:
    """Return the single user partition key."""
    return USER_PK


# Shoot keys
def shoot_sk(shoot_date: str, shoot_id: str) -> str:
    """Generate sort key for a shoot: SHOOT#YYYY-MM-DD#<shootId>"""
    return f"SHOOT#{shoot_date}#{shoot_id}"


def shoot_gsi1_pk(camera_id: str) -> str:
    """Generate GSI1 partition key for camera queries: CAMERA#<cameraId>"""
    return f"CAMERA#{camera_id}"


def shoot_gsi1_sk(shoot_date: str, shoot_id: str) -> str:
    """Generate GSI1 sort key: <YYYY-MM-DD>#<shootId>"""
    return f"{shoot_date}#{shoot_id}"


def shoot_gsi2_pk(film_id: str) -> str:
    """Generate GSI2 partition key for film queries: FILM#<filmId>"""
    return f"FILM#{film_id}"


def shoot_gsi2_sk(shoot_date: str, shoot_id: str) -> str:
    """Generate GSI2 sort key: <YYYY-MM-DD>#<shootId>"""
    return f"{shoot_date}#{shoot_id}"


# Reference item keys
def camera_sk(camera_id: str) -> str:
    """Generate sort key for a camera: CAMERA#<cameraId>"""
    return f"CAMERA#{camera_id}"


def lens_sk(lens_id: str) -> str:
    """Generate sort key for a lens: LENS#<lensId>"""
    return f"LENS#{lens_id}"


def film_sk(film_id: str) -> str:
    """Generate sort key for a film: FILM#<filmId>"""
    return f"FILM#{film_id}"


def developer_sk(developer_id: str) -> str:
    """Generate sort key for a developer: DEV#<developerId>"""
    return f"DEV#{developer_id}"


# Stock keys
def stock_sk(film_id: str) -> str:
    """Generate sort key for stock: STOCK#FILM#<filmId>"""
    return f"STOCK#FILM#{film_id}"


# Key prefix constants for queries
SHOOT_PREFIX = "SHOOT#"
CAMERA_PREFIX = "CAMERA#"
LENS_PREFIX = "LENS#"
FILM_PREFIX = "FILM#"
DEVELOPER_PREFIX = "DEV#"
STOCK_PREFIX = "STOCK#FILM#"


def extract_shoot_id(sk: str) -> str:
    """Extract shoot ID from shoot sort key."""
    # SK format: SHOOT#YYYY-MM-DD#<shootId>
    parts = sk.split('#')
    if len(parts) >= 3:
        return '#'.join(parts[2:])  # Handle IDs that might contain #
    return ""


def extract_id_from_sk(sk: str) -> str:
    """Extract ID from reference item sort key (CAMERA#id, LENS#id, etc)."""
    parts = sk.split('#', 1)
    if len(parts) == 2:
        return parts[1]
    return ""
