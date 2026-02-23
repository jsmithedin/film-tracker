"""
Unit tests for Pydantic model validation.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

import pytest
from pydantic import ValidationError
from app.models import (
    CameraCreate, FilmCreate, ShootCreate, StockUpdate
)


def test_camera_create_valid():
    """Test valid camera creation."""
    camera = CameraCreate(name="Nikon F3")
    assert camera.name == "Nikon F3"


def test_camera_create_empty_name():
    """Test camera creation with empty name fails."""
    try:
        CameraCreate(name="")
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_film_create_valid():
    """Test valid film creation."""
    film = FilmCreate(
        manufacturer="Kodak",
        name="Tri-X 400",
        iso=400,
        format="35mm",
        filmType="BW"
    )
    assert film.manufacturer == "Kodak"
    assert film.name == "Tri-X 400"
    assert film.iso == 400
    assert film.format == "35mm"
    assert film.filmType == "BW"


def test_film_create_invalid_format():
    """Test film creation with invalid format fails."""
    try:
        FilmCreate(
            name="Test Film",
            format="110",  # Invalid format
            filmType="BW"
        )
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_film_create_invalid_film_type():
    """Test film creation with invalid film type fails."""
    try:
        FilmCreate(
            name="Test Film",
            format="35mm",
            filmType="Infrared"  # Invalid film type
        )
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_film_create_optional_fields():
    """Test film creation with optional fields."""
    film = FilmCreate(
        name="Test Film",
        format="120",
        filmType="Colour"
    )
    assert film.manufacturer is None
    assert film.iso is None


def test_shoot_create_valid():
    """Test valid shoot creation."""
    shoot = ShootCreate(
        shootDate="2026-01-15",
        cameraId="01HQZX1234567890ABCDEFGHIJ",
        filmId="01HQZY9876543210ZYXWVUTSRQ",
        format="35mm",
        filmType="BW"
    )
    assert shoot.shootDate == "2026-01-15"
    assert shoot.cameraId == "01HQZX1234567890ABCDEFGHIJ"
    assert shoot.filmId == "01HQZY9876543210ZYXWVUTSRQ"
    assert shoot.format == "35mm"
    assert shoot.filmType == "BW"


def test_shoot_create_invalid_date_format():
    """Test shoot creation with invalid date format fails."""
    try:
        ShootCreate(
            shootDate="15-01-2026",  # Wrong format
            cameraId="01HQZX1234567890ABCDEFGHIJ",
            filmId="01HQZY9876543210ZYXWVUTSRQ",
            format="35mm",
            filmType="BW"
        )
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_shoot_create_invalid_date():
    """Test shoot creation with invalid date fails."""
    try:
        ShootCreate(
            shootDate="2026-13-45",  # Invalid date
            cameraId="01HQZX1234567890ABCDEFGHIJ",
            filmId="01HQZY9876543210ZYXWVUTSRQ",
            format="35mm",
            filmType="BW"
        )
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_shoot_create_with_optional_fields():
    """Test shoot creation with optional fields."""
    shoot = ShootCreate(
        shootDate="2026-01-15",
        cameraId="01HQZX1234567890ABCDEFGHIJ",
        lensId="01HQZZ1111111111111111111",
        filmId="01HQZY9876543210ZYXWVUTSRQ",
        developerId="01HQZW2222222222222222222",
        format="120",
        filmType="Colour",
        iso=400,
        pushedRaw="+1",
        pushedStops=1.0,
        subject="Street photography",
        notes="Great light today"
    )
    assert shoot.lensId == "01HQZZ1111111111111111111"
    assert shoot.developerId == "01HQZW2222222222222222222"
    assert shoot.iso == 400
    assert shoot.pushedRaw == "+1"
    assert shoot.pushedStops == 1.0
    assert shoot.subject == "Street photography"
    assert shoot.notes == "Great light today"


def test_stock_update_valid():
    """Test valid stock update."""
    stock = StockUpdate(quantity=10)
    assert stock.quantity == 10


def test_stock_update_zero():
    """Test stock update with zero quantity."""
    stock = StockUpdate(quantity=0)
    assert stock.quantity == 0


def test_stock_update_negative():
    """Test stock update with negative quantity fails."""
    try:
        StockUpdate(quantity=-5)
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_shoot_create_missing_required_fields():
    """Test shoot creation with missing required fields fails."""
    try:
        ShootCreate(
            shootDate="2026-01-15",
            cameraId="01HQZX1234567890ABCDEFGHIJ"
            # Missing filmId, format, filmType
        )
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


if __name__ == '__main__':
    # Run tests
    test_camera_create_valid()
    test_camera_create_empty_name()
    test_film_create_valid()
    test_film_create_invalid_format()
    test_film_create_invalid_film_type()
    test_film_create_optional_fields()
    test_shoot_create_valid()
    test_shoot_create_invalid_date_format()
    test_shoot_create_invalid_date()
    test_shoot_create_with_optional_fields()
    test_stock_update_valid()
    test_stock_update_zero()
    test_stock_update_negative()
    test_shoot_create_missing_required_fields()
    print("All validation tests passed!")
