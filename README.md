# Page Pulse — URL Auditor

**Live URL**: [https://page-pulse-auditor-xyzm.onrender.com](https://page-pulse-auditor-xyzm.onrender.com)

> **AI Use & Human Directives Statement**
> I used Gemini (Advanced AI Coding Assistant) to help bootstrap the FastAPI boilerplate, write the initial BeautifulSoup4 parsing logic, and generate the unit test suites. However, I actively directed the implementation by:
> 1. Restructuring the codebase to use Python (FastAPI/pytest) instead of Node.js.
> 2. Directing the API architecture to return consistent, structured JSON error responses rather than arbitrary messages.
> 3. Designing strict URL validation rules to filter out unsafe protocols like `ftp://` and `javascript:`.
> 4. Instructing the removal of complex animations in favor of a clean, lightweight loading spinner to prioritize code and test quality.
> 5. Verifying parsing behavior on complex static pages (like `tetw.org`) and edge cases.

---

Page Pulse is an engineering-first, high-fidelity SEO and page audit tool. It accepts a target web page URL, validates it for security, streams and fetches the HTML response under strict timeout policies, and parses critical on-page SEO signals and calculates a point-deduction SEO performance score.

---

## Architecture Flow

```text
  [ Client Browser ]
          │  
          ▼  (POST /api/audit { "url": "..." })
  [ FastAPI App (src/main.py) ]
          │  
          ▼  (Resolve router & check URL scheme validation)
  [ Router / Controller (src/routers/audit.py) ]
          │  
          ▼  (Execute network call, stream & inspect headers)
  [ Fetch Service (src/services/fetch_page.py) ]
          │  
          ▼  (Check content-type, download HTML, calculate response time)
  [ Parsing Service (src/services/parse_html.py) ] ── (BeautifulSoup4 Engine)
          │  
          ▼  (Strip code blocks, parse SEO tokens, deduct score rules)
  [ Formatted JSON response compiled & returned ]
```

---

## API Contract

### Perform Page Audit
- **Endpoint**: `/api/audit`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`

#### Request Payload
```json
{
  "url": "https://example.com"
}
```

#### Success Response (`200 OK`)
```json
{
  "success": true,
  "data": {
    "title": "Example Domain",
    "titleLength": 14,
    "metaDescription": "This domain is for use in illustrative examples in documents. You may use this domain in literature without prior coordination.",
    "metaDescriptionLength": 125,
    "h1Count": 1,
    "wordCount": 125,
    "images": {
      "total": 0,
      "missingAltCount": 0,
      "missingAltPercentage": 0.0,
      "missingAltDetails": []
    },
    "seoScore": 100,
    "url": "https://example.com",
    "httpStatus": 200,
    "responseTimeMs": 185.2
  }
}
```

#### Error Response (`400 Bad Request` / `504 Gateway Timeout` / `500 Internal Server Error`)
The API returns a consistent JSON payload when operations fail.
```json
{
  "success": false,
  "error": {
    "code": "INVALID_URL",
    "message": "Unsupported protocol: 'ftp'. Only http:// and https:// are accepted."
  }
}
```

**Common Error Codes:**
- `INVALID_URL`: URL is missing, malformed, or has an unsupported protocol (only `http` and `https` allowed).
- `UNSUPPORTED_CONTENT_TYPE`: The targeted URL pointed to a non-HTML file (e.g. image, PDF, audio, zip). Checked before downloading the body to prevent server overhead.
- `TIMEOUT`: The target server failed to complete the connection within the 5.0 seconds limit.
- `CONNECTION_FAILED`: DNS lookup failure, host down, or socket network errors.
- `PARSING_FAILED`: General error during BeautifulSoup processing.
- `INTERNAL_ERROR`: Catch-all for unexpected backend failures.

---

## Key Design Decisions

### Decision 1: BeautifulSoup4 over Full Browser Automation (Puppeteer / Playwright)
- **Reasoning**: Headless browsers incur significant CPU and RAM overhead, slow down test cycles, and increase container hosting costs. For parsing raw metadata, static HTML headers, and structure, parsing HTML strings with `BeautifulSoup` (via the standard, secure `html.parser`) is several orders of magnitude faster and highly efficient.
- **Trade-off**: The auditor will not parse text or tags rendered purely via client-side Javascript (e.g. client-side single-page applications). This is documented as expected behavior for static SEO analysis.

### Decision 2: Stream-based Headers Inspection & Timeout Protection
- **Reasoning**: To prevent denial of service (DoS) and excessive memory consumption, the fetching service uses HTTPX streaming (`client.stream`). It inspects the response headers before downloading the payload. If the `Content-Type` is not HTML (e.g., a 2GB zip or a large binary image), the connection is closed immediately.
- **Timeout**: Enforces a strict 5.0-second limit on connection and read cycles to prevent hanging threads.

### Decision 3: Decoupled Parsing Engine for Test Isolation
- **Reasoning**: The HTML parsing and SEO scoring logic (`src/services/parse_html.py`) is entirely self-contained. It accepts raw HTML and returning a clean dictionary. It has no dependencies on FastAPI, HTTP requests, or database states.
- **Benefits**: Allows executing the test suite (`tests/test_parse_html.py`) instantly using `pytest` without booting mock servers or mock API routes.

---

## Setup & Running Guide

### 1. Prerequisite
Ensure Python 3.10+ is installed on the machine.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Unit Tests
Validate the parsing engine and url filters using pytest:
```bash
python -m pytest
```

### 4. Boot the Development Server
```bash
python -m uvicorn src.main:app --reload
```
Once started, open `http://127.0.0.1:8000` in your web browser.
