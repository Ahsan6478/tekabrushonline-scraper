"""Teka Brush Online product scraper.

Extracts product data (cosmetic brushes, spa equipment, skincare tools)
from tekabrushonline.com and exports to CSV/JSON.

Usage:
    python main.py                          # Scrape all categories
    python main.py --cookie "ASP.NET_SessionId=abc123"  # Custom session cookie
"""

import argparse
import logging
from pathlib import Path

import pandas as pd
import requests

from scraper import load_categories, fetch_category_products, scrape_product_details

OUTPUT_DIR = Path(__file__).parent / "output"
CATEGORIES_FILE = Path(__file__).parent / "categories.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("tekabrush")


def main():
    parser = argparse.ArgumentParser(description="Scrape products from tekabrushonline.com")
    parser.add_argument("--cookie", type=str, default="", help="Session cookie string for authentication")
    args = parser.parse_args()

    if not CATEGORIES_FILE.exists():
        logger.error("Categories file not found: %s", CATEGORIES_FILE)
        return

    # Set up session with cookies
    session = requests.Session()
    if args.cookie:
        session.headers["Cookie"] = args.cookie

    categories = load_categories(CATEGORIES_FILE)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_products = []

    for cat in categories:
        logger.info("=== %s ===", cat["category"])

        product_links = fetch_category_products(cat["url"], session)

        for product in product_links:
            details = scrape_product_details(
                product_url=product["url"],
                short_description=product["short_description"],
                category=cat["category"],
                session=session,
            )
            if details:
                all_products.append(details)

        # Incremental save
        _save(all_products)

    logger.info("Scraping complete. Total products: %d", len(all_products))


def _save(records: list[dict]):
    """Save records to CSV and JSON."""
    if not records:
        return
    df = pd.DataFrame(records)
    df.to_csv(OUTPUT_DIR / "products.csv", index=False)
    df.to_json(OUTPUT_DIR / "products.json", orient="records", indent=2)


if __name__ == "__main__":
    main()
