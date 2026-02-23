"""
Unit tests for cursor encoding/decoding.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from app.models import encode_cursor, decode_cursor


def test_encode_cursor_none():
    """Test encoding None returns None."""
    result = encode_cursor(None)
    assert result is None


def test_encode_cursor_empty_dict():
    """Test encoding empty dict returns None."""
    result = encode_cursor({})
    assert result is None


def test_encode_decode_cursor_simple():
    """Test encoding and decoding a simple cursor."""
    last_key = {
        'PK': 'USER#ME',
        'SK': 'SHOOT#2026-01-15#01HQZX1234567890ABCDEFGHIJ'
    }
    
    encoded = encode_cursor(last_key)
    assert encoded is not None
    assert isinstance(encoded, str)
    
    decoded = decode_cursor(encoded)
    assert decoded == last_key


def test_encode_decode_cursor_with_gsi():
    """Test encoding and decoding cursor with GSI keys."""
    last_key = {
        'PK': 'USER#ME',
        'SK': 'SHOOT#2026-01-15#01HQZX1234567890ABCDEFGHIJ',
        'GSI1PK': 'CAMERA#01HQZY9876543210ZYXWVUTSRQ',
        'GSI1SK': '2026-01-15#01HQZX1234567890ABCDEFGHIJ'
    }
    
    encoded = encode_cursor(last_key)
    decoded = decode_cursor(encoded)
    assert decoded == last_key


def test_decode_cursor_none():
    """Test decoding None returns None."""
    result = decode_cursor(None)
    assert result is None


def test_decode_cursor_empty_string():
    """Test decoding empty string returns None."""
    result = decode_cursor('')
    assert result is None


def test_decode_cursor_invalid():
    """Test decoding invalid cursor returns None."""
    result = decode_cursor('invalid-cursor-string')
    assert result is None


def test_cursor_roundtrip_complex():
    """Test roundtrip with complex data."""
    last_key = {
        'PK': 'USER#ME',
        'SK': 'SHOOT#2026-12-31#01HQZZ9999999999999999999',
        'GSI1PK': 'CAMERA#01HQZY1111111111111111111',
        'GSI1SK': '2026-12-31#01HQZZ9999999999999999999',
        'GSI2PK': 'FILM#01HQZX2222222222222222222',
        'GSI2SK': '2026-12-31#01HQZZ9999999999999999999'
    }
    
    encoded = encode_cursor(last_key)
    decoded = decode_cursor(encoded)
    
    assert decoded == last_key
    assert decoded['PK'] == last_key['PK']
    assert decoded['SK'] == last_key['SK']
    assert decoded['GSI1PK'] == last_key['GSI1PK']
    assert decoded['GSI2PK'] == last_key['GSI2PK']


def test_cursor_url_safe():
    """Test that encoded cursor is URL-safe."""
    last_key = {
        'PK': 'USER#ME',
        'SK': 'SHOOT#2026-01-15#01HQZX1234567890ABCDEFGHIJ'
    }
    
    encoded = encode_cursor(last_key)
    
    # URL-safe base64 should not contain +, /, or =
    # (or = might be present but should be minimal)
    assert '+' not in encoded
    assert '/' not in encoded


if __name__ == '__main__':
    # Run tests
    test_encode_cursor_none()
    test_encode_cursor_empty_dict()
    test_encode_decode_cursor_simple()
    test_encode_decode_cursor_with_gsi()
    test_decode_cursor_none()
    test_decode_cursor_empty_string()
    test_decode_cursor_invalid()
    test_cursor_roundtrip_complex()
    test_cursor_url_safe()
    print("All cursor tests passed!")
