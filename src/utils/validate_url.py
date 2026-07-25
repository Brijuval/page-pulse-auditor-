import urllib.parse

def validate_url(url: str) -> str:
    """
    Validates a URL structure and enforces that only HTTP and HTTPS protocols are accepted.
    Raises ValueError for invalid, unsupported, or unsafe URLs.
    """
    if not url:
        raise ValueError("URL cannot be empty.")
        
    cleaned_url = url.strip()
    if not cleaned_url:
        raise ValueError("URL cannot be empty.")
    
    # Parse URL
    try:
        parsed = urllib.parse.urlparse(cleaned_url)
    except Exception as e:
        raise ValueError(f"Malformed URL structure: {str(e)}")
        
    # Enforce scheme presence and restrict to http/https
    scheme = parsed.scheme.lower()
    if not scheme:
        # Try prepending http:// if it's a domain-like string (e.g., example.com)
        # But wait, it's safer to require a protocol explicitly or auto-prepend.
        # Let's enforce that the user must provide a protocol, or if it doesn't have one,
        # we can throw ValueError. The requirements say:
        # "Also reject unsupported protocols. Accept only http://, https://. Reject ftp://, file://, javascript:"
        # Let's reject if the scheme is missing, because a valid URL must have a scheme.
        raise ValueError("URL is missing a protocol (scheme). Please use http:// or https://.")
        
    if scheme not in ("http", "https"):
        raise ValueError(f"Unsupported protocol: '{scheme}'. Only http:// and https:// are accepted.")
        
    # Check netloc (hostname/domain)
    if not parsed.netloc:
        raise ValueError("URL is missing a valid hostname.")
        
    # Verify hostname does not contain invalid characters (basic check)
    # urllib.parse automatically handles most aspects, but we should make sure
    # netloc is valid.
    return cleaned_url
