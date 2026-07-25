from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.utils.validate_url import validate_url
from src.services.fetch_page import fetch_page
from src.services.parse_html import parse_html

router = APIRouter()

class AuditRequest(BaseModel):
    url: str = Field(..., description="The URL of the website to audit.")

@router.post("/audit")
def perform_audit(request: AuditRequest):
    """
    POST /api/audit
    Accepts a URL, validates it, fetches the HTML page, analyzes SEO parameters,
    and returns a structured JSON audit report.
    """
    # 1. URL Validation
    try:
        validated_url = validate_url(request.url)
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": {
                    "code": "INVALID_URL",
                    "message": str(e)
                }
            }
        )

    # 2. Fetch the page
    try:
        http_status, response_time, html_content = fetch_page(validated_url)
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": {
                    "code": "UNSUPPORTED_CONTENT_TYPE",
                    "message": str(e)
                }
            }
        )
    except TimeoutError as e:
        return JSONResponse(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            content={
                "success": False,
                "error": {
                    "code": "TIMEOUT",
                    "message": str(e)
                }
            }
        )
    except ConnectionError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": {
                    "code": "CONNECTION_FAILED",
                    "message": str(e)
                }
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": f"An unexpected error occurred while fetching the page: {str(e)}"
                }
            }
        )

    # 3. Parse and analyze HTML
    try:
        report = parse_html(html_content, validated_url)
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": {
                    "code": "PARSING_FAILED",
                    "message": f"Failed to analyze HTML content: {str(e)}"
                }
            }
        )

    # 4. Construct response
    report["url"] = validated_url
    report["httpStatus"] = http_status
    report["responseTimeMs"] = response_time

    return {
        "success": True,
        "data": report
    }
