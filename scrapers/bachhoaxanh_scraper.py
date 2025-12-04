"""
Bách Hóa Xanh scraper implementation.
"""

from selenium.webdriver.common.by import By
import time
import sys
import os
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from scrapers.base_scraper import BaseScraper
    from scrapers.utils import clean_price, extract_unit, scroll_to_bottom, get_driver
except ImportError:
    from base_scraper import BaseScraper
    from utils import clean_price, extract_unit, scroll_to_bottom, get_driver


class BachHoaXanhScraper(BaseScraper):
    """Scraper for bachhoaxanh.com"""

    BASE_URL = "https://www.bachhoaxanh.com"

    def __init__(self, headless=True):
        super().__init__("Bach Hoa Xanh", headless)

    def get_category_urls(self):
        """Return validated category URLs with products."""
        with open('data/raw/valid_product_urls.txt', 'r', encoding='utf-8') as f:
            category_urls = [line.strip() for line in f if line.strip()]

        print(f"  Using {len(category_urls)} validated categories")
        return category_urls

    def scrape_category(self, url):
        """Scrape products from a category page."""
        category_name = self._extract_category(url)

        self.driver.get(url)
        time.sleep(5)

        # Scroll gradually to load all products
        print(f"    Loading products...", end='', flush=True)
        prev_count = 0
        no_change_count = 0

        while no_change_count < 5:
            # Scroll down gradually (not to bottom)
            self.driver.execute_script("window.scrollBy(0, 800);")
            time.sleep(2)

            # Scroll up a bit then down to trigger lazy load
            self.driver.execute_script("window.scrollBy(0, -200);")
            time.sleep(1)
            self.driver.execute_script("window.scrollBy(0, 400);")
            time.sleep(2)

            # Count products using box_product selector
            products = self.driver.find_elements(By.CSS_SELECTOR, "div.box_product")
            current_count = len(products)

            if current_count > prev_count:
                print(".", end='', flush=True)
                prev_count = current_count
                no_change_count = 0
            else:
                no_change_count += 1

        print()

        # Extract product data
        product_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.box_product")
        print(f"    Found {len(product_elements)} products")

        products = []
        for elem in product_elements:
            try:
                product_data = self._extract_product_data(elem, category_name)
                if product_data:
                    products.append(product_data)
            except:
                continue

        return products

    def _extract_product_data(self, element, category_name):
        """Extract product information from element."""
        try:
            name = element.find_element(By.TAG_NAME, "h3").text.strip()
            if not name:
                return None

            # Get selling price
            price_text = element.find_element(By.CSS_SELECTOR, "div.product_price").text.strip()
            selling_price = clean_price(price_text)

            # Get original price (strikethrough price) if exists
            original_price = None
            try:
                original_price_elem = element.find_element(By.CSS_SELECTOR, "span.line-through")
                original_price = clean_price(original_price_elem.text.strip())
            except:
                pass

            # Get discount percent if exists
            discount_percent = None
            try:
                # Look for discount badge containing "-XX%"
                discount_elems = element.find_elements(By.CSS_SELECTOR, "span")
                for elem in discount_elems:
                    text = elem.text.strip()
                    if text.startswith('-') and text.endswith('%'):
                        # Extract number from "-15%" -> 15
                        discount_percent = int(text.replace('-', '').replace('%', ''))
                        break
            except:
                pass

            # Get link
            try:
                link = element.find_element(By.TAG_NAME, "a").get_attribute("href")
            except:
                link = None

            unit_volume, unit_type = extract_unit(name)

            return {
                "product_name": name,
                "selling_price": selling_price,
                "original_price": original_price,
                "discount_percent": discount_percent,
                "unit_volume": unit_volume,
                "unit_type": unit_type,
                "url": link,
                "category": category_name,
            }

        except:
            return None

    def _extract_category(self, url):
        """Extract category name from URL."""
        if not url:
            return None
        parts = url.rstrip("/").split("/")
        if len(parts) > 3:
            return parts[-1].replace("-", " ").title()
        return None


def main():
    """Run scraper standalone."""
    with BachHoaXanhScraper(headless=True) as scraper:
        print(f"\nStarting {scraper.store_name} scraper...")

        df = scraper.scrape_all()
        print(f"\nTotal: {len(df)} products scraped")

        if not df.empty:
            print(df.head())
            filepath = scraper.save()
            print(f"\nSaved to: {filepath}")
        else:
            print("\nNo products found!")


if __name__ == "__main__":
    main()
