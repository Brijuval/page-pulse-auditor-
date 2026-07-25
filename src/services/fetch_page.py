import time
import httpx

def fetch_page(url: str, timeout_seconds: float = 5.0) -> tuple[int, float, str]:
    """
    Fetches the HTML page content for a given URL using httpx.
    Enforces a timeout and validates the content type before downloading the response body.
    Returns: (http_status_code, response_time_ms, html_content)
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    start_time = time.perf_counter()

    try:
        # Use stream to check headers prior to reading the entire response body
        with httpx.Client(timeout=timeout_seconds, follow_redirects=True) as client:
            with client.stream("GET", url, headers=headers) as response:
                
                # Check Content-Type header to avoid fetching large non-HTML assets
                content_type = response.headers.get("content-type", "").lower()
                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    raise ValueError(f"Unsupported content type: '{content_type}'. Only HTML pages can be audited.")

                # Read response body
                response.read()

                end_time = time.perf_counter()
                response_time_ms = round((end_time - start_time) * 1000.0, 1)

                return response.status_code, response_time_ms, response.text

    except httpx.ConnectTimeout:
        raise TimeoutError("Connection timed out. The server took too long to respond.")
    except httpx.ReadTimeout:
        raise TimeoutError("Read timed out. The server took too long to send data.")
    except httpx.NetworkError as e:
        raise ConnectionError(f"Network error: Unable to connect to host. Domain may be down or invalid. Detail: {str(e)}")
    except ValueError as e:
        # Pass content type error along
        raise e
    except Exception as e:
        # Catch-all for other HTTPX exceptions (e.g. ProtocolError)
        raise ConnectionError(f"Failed to fetch page: {str(e)}")
