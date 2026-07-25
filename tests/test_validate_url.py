import pytest
from src.utils.validate_url import validate_url

def test_validate_url_valid_http():
    assert validate_url("http://example.com") == "http://example.com"
    assert validate_url("http://localhost:8000/test") == "http://localhost:8000/test"

def test_validate_url_valid_https():
    assert validate_url("https://google.com/search?q=test") == "https://google.com/search?q=test"

def test_validate_url_empty():
    with pytest.raises(ValueError, match="URL cannot be empty."):
        validate_url("")
    with pytest.raises(ValueError, match="URL cannot be empty."):
        validate_url("   ")

def test_validate_url_missing_scheme():
    with pytest.raises(ValueError, match="missing a protocol"):
        validate_url("example.com")
    with pytest.raises(ValueError, match="missing a protocol"):
        validate_url("//example.com/test")

def test_validate_url_unsupported_schemes():
    unsupported = ["ftp://ftp.example.com", "file:///etc/passwd", "javascript:alert(1)", "data:text/html,abc"]
    for url in unsupported:
        with pytest.raises(ValueError, match="Unsupported protocol"):
            validate_url(url)

def test_validate_url_missing_hostname():
    with pytest.raises(ValueError, match="missing a valid hostname"):
        validate_url("https://")
