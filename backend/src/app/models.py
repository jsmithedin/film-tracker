"""
Pydantic models for request/response validation.
"""
from typing import Optional, Literal, List, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date


# Enums
FormatType = Literal["35mm", "120"]
FilmTypeEnum = Literal["BW", "Colour", "Slide"]


# Base models
class TimestampMixin(BaseModel):
    createdAt: str
    updatedAt: str


# Reference data models
class CameraBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)


class CameraCreate(CameraBase):
    pass


class CameraUpdate(CameraBase):
    pass


class Camera(CameraBase, TimestampMixin):
    cameraId: str


class LensBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)


class LensCreate(LensBase):
    pass


class LensUpdate(LensBase):
    pass


class Lens(LensBase, TimestampMixin):
    lensId: str


class FilmBase(BaseModel):
    manufacturer: Optional[str] = Field(None, max_length=100)
    name: str = Field(..., min_length=1, max_length=200)
    iso: Optional[int] = Field(None, ge=1, le=12800)
    format: FormatType
    filmType: FilmTypeEnum


class FilmCreate(FilmBase):
    pass


class FilmUpdate(FilmBase):
    pass


class Film(FilmBase, TimestampMixin):
    filmId: str


class DeveloperBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    dilution: Optional[str] = Field(None, max_length=50)
    devType: Optional[str] = Field(None, max_length=50)


class DeveloperCreate(DeveloperBase):
    pass


class DeveloperUpdate(DeveloperBase):
    pass


class Developer(DeveloperBase, TimestampMixin):
    developerId: str


# All references response
class AllReferencesResponse(BaseModel):
    cameras: List[Camera]
    lenses: List[Lens]
    films: List[Film]
    developers: List[Developer]


# Shoot models
class ShootBase(BaseModel):
    shootDate: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$')
    cameraId: str = Field(..., min_length=1)
    lensId: Optional[str] = None
    filmId: str = Field(..., min_length=1)
    developerId: Optional[str] = None
    format: FormatType
    filmType: FilmTypeEnum
    iso: Optional[int] = Field(None, ge=1, le=12800)
    pushedRaw: Optional[str] = Field(None, max_length=50)
    pushedStops: Optional[float] = None
    subject: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = Field(None, max_length=2000)

    @field_validator('shootDate')
    @classmethod
    def validate_date(cls, v: str) -> str:
        """Validate date format."""
        try:
            date.fromisoformat(v)
            return v
        except ValueError:
            raise ValueError('Invalid date format. Expected YYYY-MM-DD')


class ShootCreate(ShootBase):
    pass


class ShootUpdate(ShootBase):
    pass


class Shoot(ShootBase, TimestampMixin):
    shootId: str


# Shoot list response with pagination
class ShootListResponse(BaseModel):
    items: List[Shoot]
    cursor: Optional[str] = None


# Stock models
class StockUpdate(BaseModel):
    quantity: int = Field(..., ge=0)


class StockItem(BaseModel):
    filmId: str
    quantity: int
    film: Film
    updatedAt: str


class StockListResponse(BaseModel):
    items: List[StockItem]


# Dashboard models
class FormatCounts(BaseModel):
    pass

    class Config:
        extra = 'allow'  # Allow dynamic keys like "35mm", "120"


class FilmTypeCounts(BaseModel):
    pass

    class Config:
        extra = 'allow'  # Allow dynamic keys like "BW", "Colour", "Slide"


class DashboardTotals(BaseModel):
    shoots: int
    byFormat: Dict[str, int]
    byFilmType: Dict[str, int]


class MonthlyCount(BaseModel):
    month: str  # YYYY-MM
    byFormat: Dict[str, int]
    total: int


class TopCamera(BaseModel):
    cameraId: str
    name: str
    count: int


class TopFilm(BaseModel):
    filmId: str
    label: str  # manufacturer + name or just name
    count: int


class DashboardSummary(BaseModel):
    year: str
    totals: DashboardTotals
    monthlyCounts: List[MonthlyCount]
    topCameras: List[TopCamera]
    topFilms: List[TopFilm]


# Error response
class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


# Cursor utilities
def encode_cursor(last_evaluated_key: Optional[Dict[str, Any]]) -> Optional[str]:
    """Encode LastEvaluatedKey as base64url cursor."""
    if not last_evaluated_key:
        return None
    import json
    import base64
    json_str = json.dumps(last_evaluated_key)
    encoded = base64.urlsafe_b64encode(json_str.encode()).decode()
    return encoded


def decode_cursor(cursor: Optional[str]) -> Optional[Dict[str, Any]]:
    """Decode base64url cursor to LastEvaluatedKey."""
    if not cursor:
        return None
    try:
        import json
        import base64
        decoded = base64.urlsafe_b64decode(cursor.encode()).decode()
        return json.loads(decoded)
    except Exception:
        return None


def get_current_timestamp() -> str:
    """Get current UTC timestamp in ISO 8601 format."""
    return datetime.utcnow().isoformat() + 'Z'
