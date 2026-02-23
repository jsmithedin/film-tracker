"""
Unit tests for key generation utilities.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from app import keys


def test_user_pk():
    """Test user partition key generation."""
    assert keys.user_pk() == "USER#ME"


def test_shoot_sk():
    """Test shoot sort key generation."""
    shoot_id = "01HQZX1234567890ABCDEFGHIJ"
    shoot_date = "2026-01-15"
    sk = keys.shoot_sk(shoot_date, shoot_id)
    assert sk == f"SHOOT#{shoot_date}#{shoot_id}"
    assert sk.startswith("SHOOT#")


def test_shoot_gsi1_keys():
    """Test GSI1 keys for camera queries."""
    camera_id = "01HQZX1234567890ABCDEFGHIJ"
    shoot_date = "2026-01-15"
    shoot_id = "01HQZY9876543210ZYXWVUTSRQ"
    
    gsi1_pk = keys.shoot_gsi1_pk(camera_id)
    gsi1_sk = keys.shoot_gsi1_sk(shoot_date, shoot_id)
    
    assert gsi1_pk == f"CAMERA#{camera_id}"
    assert gsi1_sk == f"{shoot_date}#{shoot_id}"


def test_shoot_gsi2_keys():
    """Test GSI2 keys for film queries."""
    film_id = "01HQZX1234567890ABCDEFGHIJ"
    shoot_date = "2026-01-15"
    shoot_id = "01HQZY9876543210ZYXWVUTSRQ"
    
    gsi2_pk = keys.shoot_gsi2_pk(film_id)
    gsi2_sk = keys.shoot_gsi2_sk(shoot_date, shoot_id)
    
    assert gsi2_pk == f"FILM#{film_id}"
    assert gsi2_sk == f"{shoot_date}#{shoot_id}"


def test_camera_sk():
    """Test camera sort key generation."""
    camera_id = "01HQZX1234567890ABCDEFGHIJ"
    sk = keys.camera_sk(camera_id)
    assert sk == f"CAMERA#{camera_id}"


def test_lens_sk():
    """Test lens sort key generation."""
    lens_id = "01HQZX1234567890ABCDEFGHIJ"
    sk = keys.lens_sk(lens_id)
    assert sk == f"LENS#{lens_id}"


def test_film_sk():
    """Test film sort key generation."""
    film_id = "01HQZX1234567890ABCDEFGHIJ"
    sk = keys.film_sk(film_id)
    assert sk == f"FILM#{film_id}"


def test_developer_sk():
    """Test developer sort key generation."""
    developer_id = "01HQZX1234567890ABCDEFGHIJ"
    sk = keys.developer_sk(developer_id)
    assert sk == f"DEV#{developer_id}"


def test_stock_sk():
    """Test stock sort key generation."""
    film_id = "01HQZX1234567890ABCDEFGHIJ"
    sk = keys.stock_sk(film_id)
    assert sk == f"STOCK#FILM#{film_id}"


def test_extract_shoot_id():
    """Test extracting shoot ID from shoot sort key."""
    shoot_id = "01HQZX1234567890ABCDEFGHIJ"
    shoot_date = "2026-01-15"
    sk = keys.shoot_sk(shoot_date, shoot_id)
    
    extracted_id = keys.extract_shoot_id(sk)
    assert extracted_id == shoot_id


def test_extract_shoot_id_with_hash_in_id():
    """Test extracting shoot ID that contains # character."""
    shoot_id = "01HQZX#TEST#ID"
    shoot_date = "2026-01-15"
    sk = keys.shoot_sk(shoot_date, shoot_id)
    
    extracted_id = keys.extract_shoot_id(sk)
    assert extracted_id == shoot_id


def test_extract_id_from_sk():
    """Test extracting ID from reference item sort keys."""
    camera_id = "01HQZX1234567890ABCDEFGHIJ"
    lens_id = "01HQZY9876543210ZYXWVUTSRQ"
    film_id = "01HQZZ1111111111111111111"
    dev_id = "01HQZW2222222222222222222"
    
    assert keys.extract_id_from_sk(keys.camera_sk(camera_id)) == camera_id
    assert keys.extract_id_from_sk(keys.lens_sk(lens_id)) == lens_id
    assert keys.extract_id_from_sk(keys.film_sk(film_id)) == film_id
    assert keys.extract_id_from_sk(keys.developer_sk(dev_id)) == dev_id


def test_key_prefixes():
    """Test key prefix constants."""
    assert keys.SHOOT_PREFIX == "SHOOT#"
    assert keys.CAMERA_PREFIX == "CAMERA#"
    assert keys.LENS_PREFIX == "LENS#"
    assert keys.FILM_PREFIX == "FILM#"
    assert keys.DEVELOPER_PREFIX == "DEV#"
    assert keys.STOCK_PREFIX == "STOCK#FILM#"


if __name__ == '__main__':
    # Run tests
    test_user_pk()
    test_shoot_sk()
    test_shoot_gsi1_keys()
    test_shoot_gsi2_keys()
    test_camera_sk()
    test_lens_sk()
    test_film_sk()
    test_developer_sk()
    test_stock_sk()
    test_extract_shoot_id()
    test_extract_shoot_id_with_hash_in_id()
    test_extract_id_from_sk()
    test_key_prefixes()
    print("All key generation tests passed!")
