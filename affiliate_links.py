# Affiliate Cloaking Configuration
# ---------------------------------
# Maps clean internal slugs to ugly external affiliate links.
# The system will automatically use these in generated content.

AFFILIATE_LINKS = {
    # AI Writing Tools
    "jasper": "https://jasper.ai?ref=aiflow",  # PLACEHOLDER - Need Real Link
    "copy-ai": "https://copy.ai?ref=aiflow",   # PLACEHOLDER - Need Real Link
    "writesonic": "https://writesonic.com?ref=aiflow", # PLACEHOLDER
    
    # SEO Tools
    "surfer-seo": "https://surferseo.com?ref=aiflow", # PLACEHOLDER
    "semrush": "https://semrush.com?ref=aiflow",     # PLACEHOLDER
    
    # ClickBank / Marketplace Offers (High Priority for Immediate Cash)
    "clickbank-top-offer": "https://hop.clickbank.net/?affiliate=YOUR_ID&vendor=VENDOR", # EXAMPLE
    
    # Hosting
    "bluehost": "https://bluehost.com/track/aiflow", # PLACEHOLDER
    "cloudways": "https://www.cloudways.com/en/?id=aiflow" # PLACEHOLDER
}

# Instructions for BP:
# 1. Update these values with REAL links as soon as Mickey provides them.
# 2. The auto-poster will read this dictionary to inject links.
