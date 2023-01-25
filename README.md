# Teka Brush Online Scraper

Product scraper for [tekabrushonline.com](https://tekabrushonline.com) — extracts cosmetic brushes, professional skincare tools, spa equipment, and salon supplies with full product details.

## Features

- **Category-based scraping** — navigates 16+ product categories with subcategories.
- **Auto-pagination** — handles multi-page category listings.
- **Full product details** — item number, price, variants, descriptions, and images.
- **Incremental saves** — writes output after each category.
- **Session support** — pass authentication cookies via CLI.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape all categories
python main.py

# With session cookie for authenticated access
python main.py --cookie "ASP.NET_SessionId=your_session_id"
```

## Output

Results saved to `output/`:
- `products.csv` / `products.json`

## Data Fields

| Field | Description |
|---|---|
| Item_no | Product part number |
| name | Product name |
| price | Cleaned price value |
| price_details | Full price string |
| min_quantity | Minimum order quantity |
| variants | Available options (size, color, etc.) |
| category | Category path |
| short_description | Listing preview text |
| main_description_text | Full description (plain text) |
| main_description_html | Full description (HTML) |
| img_urls | Product image URLs |
| item_url | Product page URL |

## Project Structure

```
tekabrush-scraper/
├── main.py                 # CLI entry point
├── scraper/
│   ├── catalog.py          # Category discovery and pagination
│   └── product.py          # Product detail extraction
├── categories.json         # Category URL mapping
├── requirements.txt
└── .gitignore
```
