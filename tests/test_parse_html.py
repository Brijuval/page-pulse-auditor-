import pytest
from src.services.parse_html import parse_html

def test_parse_html_happy_path():
    html = """
    <!DOCTYPE html>
    <html>
      <head>
        <title>Optimal Title - Page Pulse Auditor</title>
        <meta name="description" content="This is an optimal description that falls right into the recommended size of between 120 and 160 characters. It is highly descriptive and SEO friendly.">
      </head>
      <body>
        <h1>Auditing Websites Made Simple</h1>
        <p>This page demonstrates that we can count words properly. Hello world, pytest is running.</p>
        <img src="/img/valid.png" alt="Valid Image alt text">
        <img src="/img/missing.png" class="decorative">
      </body>
    </html>
    """
    result = parse_html(html, "https://example.com")
    
    assert result["title"] == "Optimal Title - Page Pulse Auditor"
    assert result["titleLength"] == len("Optimal Title - Page Pulse Auditor")
    assert "recommended size" in result["metaDescription"]
    assert result["h1Count"] == 1
    assert result["wordCount"] > 10
    
    # Image alt verification
    assert result["images"]["total"] == 2
    assert result["images"]["missingAltCount"] == 1
    assert result["images"]["missingAltPercentage"] == 50.0
    assert len(result["images"]["missingAltDetails"]) == 1
    assert result["images"]["missingAltDetails"][0]["src"] == "/img/missing.png"
    assert result["images"]["missingAltDetails"][0]["class"] == "decorative"
    
    # Score verification:
    # Starting score = 100
    # Title (length is 36, which is in [30, 60]): 0 deduction
    # Meta (length is 144, which is in [120, 160]): 0 deduction
    # H1 count is 1: 0 deduction
    # Image alt deduction: min(20, round(50.0 * 0.2)) = min(20, 10) = 10
    # Expected score: 90
    assert result["seoScore"] == 90

def test_parse_html_missing_title():
    # Test completely missing title
    html = """
    <html>
      <head>
        <meta name="description" content="This is an optimal description that falls right into the recommended size of between 120 and 160 characters. It is highly descriptive and SEO friendly.">
      </head>
      <body>
        <h1>Auditing Websites Made Simple</h1>
      </body>
    </html>
    """
    result = parse_html(html, "https://example.com")
    assert result["title"] is None
    # Deduction: -10 for missing title
    assert result["seoScore"] == 90 # 100 - 10

    # Test empty title tag
    html_empty = """
    <html>
      <head>
        <title>   </title>
        <meta name="description" content="This is an optimal description that falls right into the recommended size of between 120 and 160 characters. It is highly descriptive and SEO friendly.">
      </head>
      <body>
        <h1>Auditing Websites Made Simple</h1>
      </body>
    </html>
    """
    result_empty = parse_html(html_empty, "https://example.com")
    assert result_empty["title"] == ""
    assert result_empty["seoScore"] == 90

def test_parse_html_out_of_bounds_lengths():
    # Title too short (<30), Meta too long (>160)
    html = """
    <html>
      <head>
        <title>Short</title>
        <meta name="description" content="This description is far too long for SEO and will exceed the limit of one hundred and sixty characters. Let's type some extra words to make sure we hit the limit and cause a length penalty. Writing more and more and more.">
      </head>
      <body>
        <h1>One</h1>
      </body>
    </html>
    """
    result = parse_html(html, "https://example.com")
    # Title: -5 (short)
    # Meta: -5 (long)
    # Score should be 90 (100 - 5 - 5)
    assert result["seoScore"] == 90

def test_parse_html_missing_description():
    html = """
    <html>
      <head>
        <title>Optimal Title - Page Pulse Auditor</title>
      </head>
      <body>
        <h1>Auditing Websites Made Simple</h1>
      </body>
    </html>
    """
    result = parse_html(html, "https://example.com")
    assert result["metaDescription"] is None
    # Deduction: -15 for missing description
    assert result["seoScore"] == 85

def test_parse_html_multiple_descriptions():
    # First description tag is empty, second has content
    html = """
    <html>
      <head>
        <title>Optimal Title - Page Pulse Auditor</title>
        <meta name="description" content="  ">
        <meta name="description" content="This is the second and valid description tag content that is in the correct length range. Good meta descriptions help rankings.">
      </head>
      <body>
        <h1>Auditing Websites Made Simple</h1>
      </body>
    </html>
    """
    result = parse_html(html, "https://example.com")
    # Should pick the first valid non-empty description
    assert "second and valid description" in result["metaDescription"]
    # Meta description length is 123, which is optimal: 0 deduction
    # Score should be 100 (H1 count is 1)
    assert result["seoScore"] == 100

def test_parse_html_h1_variations():
    # No H1s: -10
    html_no_h1 = """
    <html>
      <head>
        <title>Optimal Title - Page Pulse Auditor</title>
        <meta name="description" content="This is an optimal description that falls right into the recommended size of between 120 and 160 characters. It is highly descriptive and SEO friendly.">
      </head>
      <body>
        <h2>Subheading</h2>
      </body>
    </html>
    """
    assert parse_html(html_no_h1, "https://example.com")["seoScore"] == 90

    # Multiple H1s: -5
    html_multiple_h1 = """
    <html>
      <head>
        <title>Optimal Title - Page Pulse Auditor</title>
        <meta name="description" content="This is an optimal description that falls right into the recommended size of between 120 and 160 characters. It is highly descriptive and SEO friendly.">
      </head>
      <body>
        <h1>Heading 1</h1>
        <h1>Heading 2</h1>
      </body>
    </html>
    """
    assert parse_html(html_multiple_h1, "https://example.com")["seoScore"] == 95

def test_parse_html_empty_or_malformed():
    # Empty string should return safe defaults without crash
    result = parse_html("", "https://example.com")
    assert result["seoScore"] == 0
    assert result["wordCount"] == 0
    assert result["images"]["total"] == 0
