"""Category discovery and product listing pagination for tekabrushonline.com."""

import json
import logging
from pathlib import Path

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


def load_categories(path: Path) -> list[dict]:
    """Load category structure from JSON and flatten into a list.

    Returns:
        List of dicts with 'url' and 'category' keys.
    """
    with open(path, "r") as f:
        data = json.load(f)

    categories = []
    for parent_name, entries in data.items():
        for key, url in entries.items():
            if key == "link":
                categories.append({"url": url, "category": parent_name})
            else:
                categories.append({"url": url, "category": f"{parent_name} > {key}"})

    logger.info("Loaded %d category URLs", len(categories))
    return categories


def fetch_category_products(url: str, session: requests.Session) -> list[dict]:
    """Fetch all product links from a category page, handling pagination.

    Args:
        url: Category listing URL.
        session: Requests session with cookies set.

    Returns:
        List of dicts with 'url' and 'short_description' keys.
    """
    resp = _get(url, session)
    if resp is None:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")

    # Check for pagination
    pager = soup.find("td", class_="product-pager-page")
    if pager:
        max_pages = int(pager.text.strip().split()[-1])
    else:
        max_pages = 1

    products = []
    for page in range(1, max_pages + 1):
        page_url = f"{url}?page={page}" if page > 1 else url

        if page > 1:
            resp = _get(page_url, session)
            if resp is None:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")

        product_table = soup.find("table", class_="product-list")
        if not product_table:
            continue

        for cell in product_table.find_all("td"):
            link_tag = cell.find("a")
            desc_div = cell.find("div", class_="product-list-text")

            if not link_tag or not link_tag.get("href"):
                continue

            product_url = link_tag["href"]
            if not product_url.startswith("http"):
                product_url = f"{BASE_URL}{product_url}"

            short_desc = ""
            if desc_div:
                short_desc = desc_div.text.replace("\r", "").replace("\n", "").replace("\t", "").strip()

            products.append({"url": product_url, "short_description": short_desc})

    logger.info("Found %d products in %s (%d pages)", len(products), url, max_pages)
    return products


def _get(url: str, session: requests.Session) -> requests.Response | None:
    """Make a GET request with error handling."""
    try:
        resp = session.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        return resp
    except requests.RequestException as e:
        logger.error("Failed to fetch %s: %s", url, e)
        return None
