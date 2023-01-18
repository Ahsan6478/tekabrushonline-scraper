"""Product detail extraction from individual product pages."""

import logging

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://tekabrushonline.com"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    ),
}


def scrape_product_details(
    product_url: str,
    short_description: str,
    category: str,
    session: requests.Session,
) -> dict | None:
    """Extract full product details from a product page.

    Args:
        product_url: Direct URL to the product page.
        short_description: Short text from the category listing.
        category: Category path string.
        session: Requests session with cookies.

    Returns:
        Product data dict, or None on failure.
    """
    try:
        resp = session.get(product_url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.error("Failed to fetch product %s: %s", product_url, e)
        return None

    soup = BeautifulSoup(resp.text, "html.parser")

    return {
        "Item_no": _text(soup.find("span", class_="prod-detail-part-value")),
        "name": _product_name(soup),
        "price": _extract_price(soup),
        "price_details": _text(soup.find("span", class_="prod-detail-cost-value")),
        "min_quantity": _attr(soup.find("input", class_="textbox-center"), "value"),
        "variants": _extract_variants(soup),
        "category": category,
        "short_description": short_description,
        "main_description_text": _description_text(soup),
        "main_description_html": _description_html(soup),
        "img_urls": _extract_images(soup),
        "item_url": product_url,
    }


def _product_name(soup: BeautifulSoup) -> str:
    """Extract product name."""
    detail = soup.find("div", class_="product-detail")
    if detail:
        h1 = detail.find("h1")
        if h1:
            return h1.text.strip()
    return ""


def _extract_price(soup: BeautifulSoup) -> str:
    """Extract cleaned price value."""
    tag = soup.find("span", class_="prod-detail-cost-value")
    if not tag:
        return ""
    raw = tag.text.split()[0] if tag.text else ""
    return raw.replace("$", "").strip()


def _extract_variants(soup: BeautifulSoup) -> str:
    """Extract variant options as comma-separated string."""
    panels = soup.find_all("div", class_="variationDropdownPanel")
    if not panels:
        return ""

    all_variants = []
    for panel in panels:
        options = panel.find_all("option")[1:]  # Skip "Select..." placeholder
        values = [
            opt.text.replace("\n", "").replace("\t", "").replace("\r", "").strip()
            for opt in options
        ]
        all_variants.extend(values)

    return ", ".join(all_variants)


def _extract_images(soup: BeautifulSoup) -> str:
    """Extract unique product image URLs."""
    container = soup.find("td", class_="prod-detail-lt")
    if not container:
        return ""

    urls = []
    for img in container.find_all("img"):
        src = img.get("src", "")
        if not src:
            continue
        full_url = src if src.startswith("http") else f"{BASE_URL}{src}"
        if full_url not in urls:
            urls.append(full_url)

    return " , ".join(urls)


def _description_text(soup: BeautifulSoup) -> str:
    """Extract description as plain text."""
    div = soup.find("div", class_="prod-detail-desc")
    if not div:
        return ""
    return div.text.replace("\xa0", " ").strip()


def _description_html(soup: BeautifulSoup) -> str:
    """Extract description as raw HTML."""
    div = soup.find("div", class_="prod-detail-desc")
    return str(div) if div else ""


def _text(tag) -> str:
    """Safely extract text from a BS4 tag."""
    return tag.text.strip() if tag else ""


def _attr(tag, key: str) -> str:
    """Safely extract an attribute from a BS4 tag."""
    if tag and tag.get(key):
        return tag[key]
    return ""
