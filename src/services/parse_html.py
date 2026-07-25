from bs4 import BeautifulSoup

def parse_html(html_content: str, url: str) -> dict:
    """
    Parses HTML content using BeautifulSoup and extracts SEO metrics.
    Calculates an SEO score out of 100 based on standard SEO rules.
    """
    # Safeguard against empty html_content
    if not html_content or not html_content.strip():
        return {
            "title": None,
            "titleLength": 0,
            "metaDescription": None,
            "metaDescriptionLength": 0,
            "h1Count": 0,
            "wordCount": 0,
            "images": {
                "total": 0,
                "missingAltCount": 0,
                "missingAltPercentage": 0.0,
                "missingAltDetails": []
            },
            "seoScore": 0
        }

    soup = BeautifulSoup(html_content, "html.parser")

    # 1. Title tag parsing
    title_tag = soup.find("title")
    title = None
    title_length = 0
    if title_tag:
        title_text = title_tag.get_text()
        # Clean title text (strip spaces)
        title = title_text.strip() if title_text else ""
        title_length = len(title)

    # 2. Meta description parsing
    # Handles missing, empty, whitespace, and multiple tags (takes first valid)
    meta_tags = soup.find_all("meta")
    meta_description = None
    meta_description_length = 0
    
    # Try to find the first meta description tag that has content
    for tag in meta_tags:
        name_attr = tag.get("name", "")
        # Convert to string and strip in case it's a list or None
        name_str = name_attr.lower().strip() if name_attr else ""
        if name_str == "description":
            content_val = tag.get("content", "")
            content_str = content_val.strip() if content_val else ""
            if content_str:
                meta_description = content_str
                meta_description_length = len(meta_description)
                break
                
    # Fallback to the first description tag even if empty, if no non-empty one was found
    if meta_description is None:
        for tag in meta_tags:
            name_attr = tag.get("name", "")
            name_str = name_attr.lower().strip() if name_attr else ""
            if name_str == "description":
                content_val = tag.get("content", "")
                meta_description = content_val.strip() if content_val else ""
                meta_description_length = len(meta_description)
                break

    # 3. H1 count parsing
    h1_count = len(soup.find_all("h1"))

    # 4. Image alt tag parsing
    img_tags = soup.find_all("img")
    total_images = len(img_tags)
    missing_alt_count = 0
    missing_alt_details = []

    for img in img_tags:
        # Check if 'alt' attribute exists
        if not img.has_attr("alt"):
            missing_alt_count += 1
            src_val = img.get("src", "")
            class_val = img.get("class", [])
            class_str = " ".join(class_val) if isinstance(class_val, list) else str(class_val or "")
            missing_alt_details.append({
                "src": src_val or "",
                "class": class_str
            })

    missing_alt_percentage = 0.0
    if total_images > 0:
        missing_alt_percentage = round((missing_alt_count / total_images) * 100.0, 1)

    # 5. Word count parsing
    # Clone soup content by string parsing would be slow, but decomposing here is safe
    # because we are already done with the main BeautifulSoup extraction.
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
        
    text_content = soup.get_text(" ")
    words = text_content.split()
    word_count = len(words)

    # 6. SEO Score Calculation
    # Starts at 100, subtract for issues
    seo_score = 100

    # Title deductions
    if title is None or title == "":
        seo_score -= 10
    elif not (30 <= title_length <= 60):
        seo_score -= 5

    # Meta description deductions
    if meta_description is None or meta_description == "":
        seo_score -= 15
    elif not (120 <= meta_description_length <= 160):
        seo_score -= 5

    # H1 deductions
    if h1_count == 0:
        seo_score -= 10
    elif h1_count > 1:
        seo_score -= 5

    # Image alt deductions (max -20 points)
    if total_images > 0:
        img_deduction = min(20, round(missing_alt_percentage * 0.2))
        seo_score -= img_deduction

    # Ensure score is never negative
    seo_score = max(0, seo_score)

    return {
        "title": title,
        "titleLength": title_length,
        "metaDescription": meta_description,
        "metaDescriptionLength": meta_description_length,
        "h1Count": h1_count,
        "wordCount": word_count,
        "images": {
            "total": total_images,
            "missingAltCount": missing_alt_count,
            "missingAltPercentage": missing_alt_percentage,
            "missingAltDetails": missing_alt_details
        },
        "seoScore": seo_score
    }
