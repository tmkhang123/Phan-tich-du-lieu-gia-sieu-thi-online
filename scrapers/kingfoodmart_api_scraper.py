"""
KingFoodMart API scraper - Uses REST API instead of Selenium.
Much faster and more reliable than browser-based scraping.
"""

import requests
import pandas as pd
import time
from datetime import datetime
import os


class KingFoodMartAPIScraper:
    """Scraper for KingFoodMart using their public API."""

    BASE_API = "https://onelife-api.kingfoodmart.com/v1/products/categories"

    # Category IDs mapped to slugs (for reference)
    CATEGORIES = {
        "213978461276998152": "trai-cay",
        "176149374743610649": "thit-ca-trung-thuy-hai-san",
        "176149966526350617": "rau-cu-qua",
        "296628454873366789": "sua-bo-pho-mai",
        "176149433782633753": "thuc-pham-dong-mat",
        "305730808843341573": "mi-goi-xuc-xich-do-hop",
        "308348609999405841": "gao-dau-bot-do-kho",
        "311261363605342212": "dau-an-nuoc-cham-gia-vi",
        "310841194756180487": "banh-tuoi-ngu-coc-an-sang",
        "306171769343970052": "tra-ca-phe-nuoc-giai-khat",
        "306188981760952325": "bia-ruou-do-uong-co-con",
        "307507869295578896": "banh-keo-an-vat",
        "307508248393551632": "kem-sua-chua",
        "309357627639334163": "cham-soc-ca-nhan",
        "308653912129274643": "do-dung-gia-dinh",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'vi-VN,vi;q=0.9,en;q=0.8',
            'Origin': 'https://kingfoodmart.com',
            'Referer': 'https://kingfoodmart.com/',
        })
        self.all_products = []

    def scrape_category(self, category_id, category_slug, limit=40):
        """Scrape all products from a category using API."""
        products = []
        page = 1
        last_page = 1

        category_name = category_slug.replace('-', ' ').title()
        print(f"\n  Scraping: {category_name}")

        while page <= last_page:
            url = f"{self.BASE_API}/{category_id}/products"
            params = {
                '_fields': 'products,pagination',
                'limit': limit,
                'page': page
            }

            try:
                response = self.session.get(url, params=params, timeout=30)

                if response.status_code != 200:
                    print(f"    Error: Status {response.status_code}")
                    break

                data = response.json()

                # Get pagination info
                pagination = data.get('pagination', {})
                last_page = pagination.get('last_page', 1)
                total = pagination.get('total', 0)

                if page == 1:
                    print(f"    Total: {total} products, {last_page} pages")

                # Extract products
                items = data.get('products', [])

                for item in items:
                    product = self._extract_product(item, category_name)
                    if product:
                        products.append(product)

                print(f"    Page {page}/{last_page}: {len(items)} products")
                page += 1

                # Small delay to be respectful
                time.sleep(0.3)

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
            name = item.get('name', '')
            if not name:
                return None

            original_price = item.get('originalPrice')
            discount_price = item.get('discountPrice')
            discount_percent = item.get('discountPercent')

            # Build product URL
            slug = item.get('slug', '')
            url = f"https://kingfoodmart.com/{slug}" if slug else None

            # Get sub-category
            sub_cate = item.get('subCate', '')

            return {
                'product_name': name,
                'selling_price': discount_price if discount_price else original_price,
                'original_price': original_price if discount_price and original_price != discount_price else None,
                'discount_percent': discount_percent,
                'unit_volume': None,
                'unit_type': None,
                'url': url,
                'category': category_name,
                # Extra data from API
                'sub_category': sub_cate.replace('-', ' ').title() if sub_cate else None,
                'in_stock': item.get('inStock', 0),
                'thumbnail': item.get('thumbnail', ''),
                'product_id': item.get('id', ''),
            }

        except Exception as e:
            return None

    def scrape_all(self):
        """Scrape all categories."""
        print(f"\n{'='*50}")
        print(f"KingFoodMart API Scraper")
        print(f"{'='*50}")
        print(f"Categories to scrape: {len(self.CATEGORIES)}")

        for i, (cat_id, cat_slug) in enumerate(self.CATEGORIES.items(), 1):
            print(f"\n[{i}/{len(self.CATEGORIES)}] {cat_slug}")
            products = self.scrape_category(cat_id, cat_slug)
            self.all_products.extend(products)
            print(f"    Collected: {len(products)} products (Total: {len(self.all_products)})")

        # Create DataFrame
        df = pd.DataFrame(self.all_products)

        if not df.empty:
            original_count = len(df)

            # Remove duplicates by product_id
            if 'product_id' in df.columns:
                df = df.drop_duplicates(subset=['product_id'], keep='first')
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
        filename = f'data/raw/kingfoodmart_api_{timestamp}.csv'

        # Save
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\nSaved to: {filename}")

        return filename


def main():
    """Run the API scraper."""
    scraper = KingFoodMartAPIScraper()

    print("\nStarting KingFoodMart API Scraper...")
    print("This uses the REST API - much faster than Selenium!\n")

    df = scraper.scrape_all()

    if not df.empty:
        print(f"\n{'='*50}")
        print("SUMMARY")
        print(f"{'='*50}")
        print(f"Total products: {len(df)}")
        print(f"Categories: {df['category'].nunique()}")

        if 'sub_category' in df.columns:
            print(f"Sub-categories: {df['sub_category'].nunique()}")

        print(f"\nPrice range: {df['selling_price'].min():,.0f} - {df['selling_price'].max():,.0f} VND")

        # Show sample
        print(f"\nSample products:")
        print(df[['product_name', 'selling_price', 'category']].head(10))

        # Save
        filepath = scraper.save(df)

        return df
    else:
        print("No products found!")
        return None


if __name__ == "__main__":
    main()
