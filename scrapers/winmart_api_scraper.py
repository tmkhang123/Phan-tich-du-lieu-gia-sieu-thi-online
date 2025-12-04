"""
WinMart API scraper - Uses REST API instead of Selenium.
Much faster and more reliable than browser-based scraping.
"""

import requests
import pandas as pd
import time
from datetime import datetime
import os


class WinMartAPIScraper:
    """Scraper for WinMart using their public API."""

    BASE_API = "https://api-crownx.winmart.vn/it/api/web/v3/item/category"
    CATEGORY_API = "https://api-crownx.winmart.vn/it/api/web/v1/category"

    # Default store (can be changed)
    STORE_CODE = "1535"
    STORE_GROUP_CODE = "1998"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'vi-VN,vi;q=0.9,en;q=0.8',
            'Origin': 'https://winmart.vn',
            'Referer': 'https://winmart.vn/',
        })
        self.all_products = []

    def get_categories(self):
        """Get all category slugs from the API or file."""
        categories = []

        # Try to read from existing file first
        categories_file = 'data/raw/winmart_categories.txt'
        if os.path.exists(categories_file):
            with open(categories_file, 'r', encoding='utf-8') as f:
                for line in f:
                    url = line.strip()
                    if '--c' in url:
                        # Extract slug from URL
                        # Example: https://winmart.vn/sua-cac-loai--c08?storeCode=1535
                        slug = url.split('winmart.vn/')[-1].split('?')[0]
                        if slug and '--c' in slug:
                            categories.append(slug)

            # Remove duplicates while preserving order
            categories = list(dict.fromkeys(categories))
            print(f"Loaded {len(categories)} categories from file")
            return categories

        print("No categories file found. Please provide category URLs.")
        return []

    def scrape_category(self, slug, page_size=50):
        """Scrape all products from a category using API."""
        products = []
        page = 1
        total_pages = 1

        category_name = slug.split('--')[0].replace('-', ' ').title()
        print(f"\n  Scraping: {category_name}")

        while page <= total_pages:
            params = {
                'orderByDesc': 'true',
                'pageNumber': page,
                'pageSize': page_size,
                'slug': slug,
                'storeCode': self.STORE_CODE,
                'storeGroupCode': self.STORE_GROUP_CODE
            }

            try:
                response = self.session.get(self.BASE_API, params=params, timeout=30)

                if response.status_code != 200:
                    print(f"    Error: Status {response.status_code}")
                    break

                data = response.json()

                # Get pagination info
                paging = data.get('paging', {})
                total_pages = paging.get('totalPages', 1)
                total_count = paging.get('totalCount', 0)

                if page == 1:
                    print(f"    Total: {total_count} products, {total_pages} pages")

                # Extract products
                items = data.get('data', {}).get('items', [])

                for item in items:
                    product = self._extract_product(item, category_name)
                    if product:
                        products.append(product)

                print(f"    Page {page}/{total_pages}: {len(items)} products")
                page += 1

                # Small delay to be respectful
                time.sleep(0.5)

            except requests.exceptions.RequestException as e:
                print(f"    Request error: {e}")
                break
            except Exception as e:
                print(f"    Error: {e}")
                break

        return products

    def _extract_product(self, item, category_name):
        """Extract product data from API response item."""
        try:
            # API provides very clean data
            name = item.get('name') or item.get('description', '')
            if not name:
                return None

            price = item.get('price')
            sale_price = item.get('salePrice')

            # Calculate discount
            discount_percent = None
            if price and sale_price and price > sale_price:
                discount_percent = round((price - sale_price) / price * 100, 1)

            # Build product URL
            seo_name = item.get('seoName', '')
            url = f"https://winmart.vn/{seo_name}" if seo_name else None

            # Get unit info
            uom_name = item.get('uomName', '')  # "Gói 6", "Hộp", etc.

            # Extract brand and detailed category from API
            brand_name = item.get('brandName', '')
            api_category = item.get('categoryName', category_name)

            return {
                'product_name': name,
                'selling_price': sale_price if sale_price else price,
                'original_price': price if sale_price and price != sale_price else None,
                'discount_percent': discount_percent,
                'unit_volume': uom_name,
                'unit_type': item.get('uom', ''),
                'url': url,
                'category': api_category,
                # Extra data from API
                'brand': brand_name,
                'barcode': item.get('barcode', ''),
                'sku': item.get('sku', ''),
                'quantity_in_stock': item.get('quantity', 0),
            }

        except Exception as e:
            return None

    def scrape_all(self):
        """Scrape all categories."""
        categories = self.get_categories()

        if not categories:
            print("No categories to scrape!")
            return pd.DataFrame()

        print(f"\n{'='*50}")
        print(f"WinMart API Scraper")
        print(f"{'='*50}")
        print(f"Categories to scrape: {len(categories)}")

        for i, slug in enumerate(categories, 1):
            print(f"\n[{i}/{len(categories)}] {slug}")
            products = self.scrape_category(slug)
            self.all_products.extend(products)
            print(f"    Collected: {len(products)} products (Total: {len(self.all_products)})")

        # Remove duplicates based on SKU or product name + price
        df = pd.DataFrame(self.all_products)

        if not df.empty:
            original_count = len(df)

            # Remove duplicates by SKU first, then by name+price
            if 'sku' in df.columns:
                df = df.drop_duplicates(subset=['sku'], keep='first')
            else:
                df = df.drop_duplicates(subset=['product_name', 'selling_price'], keep='first')

            print(f"\n{'='*50}")
            print(f"Removed {original_count - len(df)} duplicates")
            print(f"Final: {len(df)} unique products")

        return df

    def save(self, df=None):
        """Save data to CSV."""
        if df is None:
            df = pd.DataFrame(self.all_products)

        if df.empty:
            print("No data to save!")
            return None

        # Create output directory
        os.makedirs('data/raw', exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'data/raw/winmart_api_{timestamp}.csv'

        # Save
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\nSaved to: {filename}")

        return filename


def main():
    """Run the API scraper."""
    scraper = WinMartAPIScraper()

    print("\nStarting WinMart API Scraper...")
    print("This uses the REST API - much faster than Selenium!\n")

    df = scraper.scrape_all()

    if not df.empty:
        print(f"\n{'='*50}")
        print("SUMMARY")
        print(f"{'='*50}")
        print(f"Total products: {len(df)}")
        print(f"Categories: {df['category'].nunique()}")
        print(f"Brands: {df['brand'].nunique()}")
        print(f"\nPrice range: {df['selling_price'].min():,.0f} - {df['selling_price'].max():,.0f} VND")

        # Show sample
        print(f"\nSample products:")
        print(df[['product_name', 'selling_price', 'category', 'brand']].head(10))

        # Save
        filepath = scraper.save(df)

        return df
    else:
        print("No products found!")
        return None


if __name__ == "__main__":
    main()
