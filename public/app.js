document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("audit-form");
  const urlInput = document.getElementById("url-input");
  const submitBtn = document.getElementById("submit-btn");
  const btnLoader = submitBtn.querySelector(".btn-loader");
  const btnText = submitBtn.querySelector(".btn-text");
  
  const errorBanner = document.getElementById("error-banner");
  const errorMessage = document.getElementById("error-message");
  
  const loadingState = document.getElementById("loading-state");
  const resultsDashboard = document.getElementById("results-dashboard");

  // Dashboard DOM Elements
  const seoScoreValue = document.getElementById("seo-score-value");
  const seoScoreLabel = document.getElementById("seo-score-label");
  const statusCode = document.getElementById("status-code");
  const statusDesc = document.getElementById("status-desc");
  const responseTime = document.getElementById("response-time");
  const latencyBadge = document.getElementById("latency-badge");
  const wordCount = document.getElementById("word-count");

  // Detailed Audit Elements
  const auditTitle = document.getElementById("audit-title");
  const titleCharCount = document.getElementById("title-char-count");
  const titleTextDisplay = document.getElementById("title-text-display");
  const titleTip = document.getElementById("title-tip");

  const auditMetaDesc = document.getElementById("audit-meta-desc");
  const metaCharCount = document.getElementById("meta-char-count");
  const metaTextDisplay = document.getElementById("meta-text-display");
  const metaTip = document.getElementById("meta-tip");

  const auditH1 = document.getElementById("audit-h1");
  const h1CountBadge = document.getElementById("h1-count-badge");
  const h1Tip = document.getElementById("h1-tip");

  const auditImages = document.getElementById("audit-images");
  const imageStatsBadge = document.getElementById("image-stats-badge");
  const imageListContainer = document.getElementById("image-list-container");
  const imageAuditTbody = document.getElementById("image-audit-tbody");
  const imagesTip = document.getElementById("images-tip");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    // Hide previous errors & results
    errorBanner.classList.add("hidden");
    resultsDashboard.classList.add("hidden");
    
    let url = urlInput.value.trim();
    if (!url) return;

    // Helper client-side check:
    // If user forgot to add http:// or https://, automatically prepend https://
    if (!/^https?:\/\//i.test(url)) {
      url = "https://" + url;
      urlInput.value = url; // Update form field visually
    }

    // Set Loading State
    setLoading(true);

    try {
      const response = await fetch("/api/audit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ url })
      });

      const result = await response.json();

      if (response.ok && result.success) {
        renderDashboard(result.data);
      } else {
        const errorMsg = result.error ? result.error.message : "An unexpected server error occurred.";
        showError(errorMsg);
      }
    } catch (err) {
      showError("Connection failed. Could not contact the audit server. Ensure the backend is running.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  });

  function setLoading(isLoading) {
    if (isLoading) {
      submitBtn.disabled = true;
      btnLoader.classList.remove("hidden");
      btnText.style.opacity = "0.5";
      loadingState.classList.remove("hidden");
    } else {
      submitBtn.disabled = false;
      btnLoader.classList.add("hidden");
      btnText.style.opacity = "1";
      loadingState.classList.add("hidden");
    }
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorBanner.classList.remove("hidden");
    // Scroll error banner into view if needed
    errorBanner.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function renderDashboard(data) {
    // 1. SEO Score
    seoScoreValue.textContent = data.seoScore;
    
    // Clear previous color classes from score ring/label
    const scoreColorClasses = ["text-success", "text-warning", "text-danger"];
    seoScoreLabel.classList.remove(...scoreColorClasses);
    
    if (data.seoScore >= 80) {
      seoScoreLabel.textContent = "Excellent";
      seoScoreLabel.classList.add("text-success");
    } else if (data.seoScore >= 50) {
      seoScoreLabel.textContent = "Needs Work";
      seoScoreLabel.classList.add("text-warning");
    } else {
      seoScoreLabel.textContent = "Poor";
      seoScoreLabel.classList.add("text-danger");
    }

    // 2. HTTP Status
    statusCode.textContent = data.httpStatus;
    statusCode.classList.remove(...scoreColorClasses);
    
    if (data.httpStatus >= 200 && data.httpStatus < 300) {
      statusCode.classList.add("text-success");
      statusDesc.textContent = "Success (2xx)";
    } else if (data.httpStatus >= 300 && data.httpStatus < 400) {
      statusCode.classList.add("text-warning");
      statusDesc.textContent = "Redirect (3xx)";
    } else {
      statusCode.classList.add("text-danger");
      statusDesc.textContent = "Client/Server Error";
    }

    // 3. Latency
    responseTime.textContent = Math.round(data.responseTimeMs);
    latencyBadge.classList.remove("bg-success", "bg-warning", "bg-danger");
    
    if (data.responseTimeMs < 300) {
      latencyBadge.textContent = "Fast";
      latencyBadge.classList.add("bg-success");
    } else if (data.responseTimeMs < 800) {
      latencyBadge.textContent = "Average";
      latencyBadge.classList.add("bg-warning");
    } else {
      latencyBadge.textContent = "Slow";
      latencyBadge.classList.add("bg-danger");
    }

    // 4. Word Count
    wordCount.textContent = data.wordCount.toLocaleString();

    // 5. Title Tag Audit
    const titleDot = auditTitle.querySelector(".audit-status-dot");
    titleDot.classList.remove("bg-success", "bg-warning", "bg-danger");
    titleTip.classList.remove("success-tip", "warning-tip");

    if (!data.title) {
      titleCharCount.textContent = "0 chars";
      titleTextDisplay.textContent = "[Missing Title Tag]";
      titleTextDisplay.classList.add("text-danger");
      titleDot.classList.add("bg-danger");
      titleTip.textContent = "Deduction: -10 points. A title tag is crucial for search engines to understand the subject of your page.";
      titleTip.classList.add("warning-tip");
    } else {
      titleCharCount.textContent = `${data.titleLength} chars`;
      titleTextDisplay.textContent = data.title;
      titleTextDisplay.classList.remove("text-danger");
      
      if (data.titleLength >= 30 && data.titleLength <= 60) {
        titleDot.classList.add("bg-success");
        titleTip.textContent = "Optimal length! Between 30 and 60 characters is perfect for desktop and mobile search engine results pages.";
        titleTip.classList.add("success-tip");
      } else {
        titleDot.classList.add("bg-warning");
        titleTip.textContent = `Deduction: -5 points. Current length is ${data.titleLength} characters. Optimal length is between 30 and 60 characters to prevent truncation.`;
        titleTip.classList.add("warning-tip");
      }
    }

    // 6. Meta Description Audit
    const metaDot = auditMetaDesc.querySelector(".audit-status-dot");
    metaDot.classList.remove("bg-success", "bg-warning", "bg-danger");
    metaTip.classList.remove("success-tip", "warning-tip");

    if (!data.metaDescription) {
      metaCharCount.textContent = "0 chars";
      metaTextDisplay.textContent = "[Missing Meta Description]";
      metaTextDisplay.classList.add("text-danger");
      metaDot.classList.add("bg-danger");
      metaTip.textContent = "Deduction: -15 points. Meta descriptions serve as advertising copy on search result listings to improve click-through rates.";
      metaTip.classList.add("warning-tip");
    } else {
      metaCharCount.textContent = `${data.metaDescriptionLength} chars`;
      metaTextDisplay.textContent = data.metaDescription;
      metaTextDisplay.classList.remove("text-danger");

      if (data.metaDescriptionLength >= 120 && data.metaDescriptionLength <= 160) {
        metaDot.classList.add("bg-success");
        metaTip.textContent = "Optimal length! Between 120 and 160 characters ensures your page summary fits nicely in search snippets.";
        metaTip.classList.add("success-tip");
      } else {
        metaDot.classList.add("bg-warning");
        metaTip.textContent = `Deduction: -5 points. Current length is ${data.metaDescriptionLength} characters. Optimal length is between 120 and 160 characters to optimize user click-through rate.`;
        metaTip.classList.add("warning-tip");
      }
    }

    // 7. Heading Structure Audit
    const h1Dot = auditH1.querySelector(".audit-status-dot");
    h1Dot.classList.remove("bg-success", "bg-warning", "bg-danger");
    h1Tip.classList.remove("success-tip", "warning-tip");

    h1CountBadge.textContent = `${data.h1Count} H1 Tag${data.h1Count === 1 ? "" : "s"}`;
    if (data.h1Count === 1) {
      h1Dot.classList.add("bg-success");
      h1Tip.textContent = "Perfect structure! Your page contains exactly one primary H1 header.";
      h1Tip.classList.add("success-tip");
    } else if (data.h1Count === 0) {
      h1Dot.classList.add("bg-danger");
      h1Tip.textContent = "Deduction: -10 points. Missing H1 tag. Ensure you have one primary title header to help structure your page content.";
      h1Tip.classList.add("warning-tip");
    } else {
      h1Dot.classList.add("bg-warning");
      h1Tip.textContent = `Deduction: -5 points. Multiple H1 tags (${data.h1Count}) found. Clean your structure to have only one main header, using H2 and H3 tags for subsections.`;
      h1Tip.classList.add("warning-tip");
    }

    // 8. Image Optimization Audit
    const imgDot = auditImages.querySelector(".audit-status-dot");
    imgDot.classList.remove("bg-success", "bg-warning", "bg-danger");
    imagesTip.classList.remove("success-tip", "warning-tip");
    
    const totalImgs = data.images.total;
    const missingAlts = data.images.missingAltCount;
    imageStatsBadge.textContent = `${missingAlts} / ${totalImgs} missing alt`;

    // Clear previous table content
    imageAuditTbody.innerHTML = "";

    if (totalImgs === 0) {
      imgDot.classList.add("bg-success");
      imageListContainer.classList.add("hidden");
      imagesTip.textContent = "No images found on this page. N/A for image optimizations.";
      imagesTip.classList.add("success-tip");
    } else if (missingAlts === 0) {
      imgDot.classList.add("bg-success");
      imageListContainer.classList.add("hidden");
      imagesTip.textContent = "Perfect score! All images on the page successfully contain an alt text attribute.";
      imagesTip.classList.add("success-tip");
    } else {
      imgDot.classList.add(missingAlts / totalImgs > 0.4 ? "bg-danger" : "bg-warning");
      imageListContainer.classList.remove("hidden");
      
      const missingPct = Math.round(data.images.missingAltPercentage);
      imagesTip.textContent = `Deduction: -${Math.min(20, Math.round(data.images.missingAltPercentage * 0.2))} points. ${missingAlts} out of ${totalImgs} images (${missingPct}%) are missing alt text descriptions. See details below.`;
      imagesTip.classList.add("warning-tip");

      // Populate list of images missing alt
      data.images.missingAltDetails.forEach(img => {
        const row = document.createElement("tr");
        
        const srcCell = document.createElement("td");
        srcCell.textContent = img.src || "[No Source Specified]";
        
        const classCell = document.createElement("td");
        classCell.textContent = img.class || "-";
        
        row.appendChild(srcCell);
        row.appendChild(classCell);
        imageAuditTbody.appendChild(row);
      });
    }

    // Display Dashboard
    resultsDashboard.classList.remove("hidden");
    
    // Smoothly scroll dashboard into view
    resultsDashboard.scrollIntoView({ behavior: "smooth", block: "start" });
  }
});
