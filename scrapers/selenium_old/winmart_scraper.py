"""
WinMart scraper implementation.
"""

from selenium.webdriver.common.by import By
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from scrapers.base_scraper import BaseScraper
    from scrapers.utils import clean_price, extract_unit, scroll_to_bottom, get_driver
except ImportError:
    from base_scraper import BaseScraper
    from utils import clean_price, extract_unit, scroll_to_bottom, get_driver


class WinMartScraper(BaseScraper):
    """Scraper for winmart.vn"""

    BASE_URL = "https://winmart.vn"

    def __init__(self, headless=True):
        super().__init__("WinMart", headless)

    def get_category_urls(self):
        """Return validated category URLs."""
        categories = []

        with open('data/raw/winmart_categories.txt', 'r', encoding='utf-8') as f:
            for line in f:
                url = line.strip()
                # Filter: only category pages (--cXXX pattern)
                if '--c' in url and 'storeCode=' in url:
                    # Skip info pages and product pages
                    if '/info/' not in url and '/products/' not in url and '/search/' not in url:
                        categories.append(url)

        print(f"  Using {len(categories)} categories")
        return categories

    def scrape_category(self, url):
        """Scrape products from a category page."""
        # Extract category name from category URL (not product URL)
        category_name = self._extract_category(url)

        self.driver.get(url)
        time.sleep(5)

        scroll_to_bottom(self.driver, pause_time=2)

        products = []
        # Try multiple selectors (WinMart uses styled-components with dynamic class names)
        selectors = [
            "[class*='product-card-two__Card']",
            "[class*='product-card__Card']",
            "div.product-card",
        ]

        product_elements = []
        for selector in selectors:
            product_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
            if product_elements:
                break

        print(f"    Found {len(product_elements)} products")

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
            # Find title
            title_elem = None
            for selector in [
                "[class*='product-card-two__Title']",
                "[class*='product-card__Title']",
                "h3",
                "h4"
            ]:
                try:
                    title_elem = element.find_element(By.CSS_SELECTOR, selector)
                    text = title_elem.text.strip()
                    if text and len(text) > 5 and not text.startswith('-') and not text.endswith('%'):
                        break
                    else:
                        title_elem = None
                except:
                    continue

            if not title_elem:
                return None

            name = title_elem.text.strip()
            if not name or name.startswith('-'):
                return None

            # Find price (original price if sale exists)
            price = None
            for selector in [
                "[class*='product-card-two__Price']",
                "[class*='product-card__Price']"
            ]:
                try:
                    price_elem = element.find_element(By.CSS_SELECTOR, selector)
                    price = clean_price(price_elem.text.strip())
                    if price:
                        break
                except:
                    continue

            # Find sale price (actual selling price)
            sale_price = None
            for selector in [
                "[class*='product-card-two__SalePrice']",
                "[class*='product-card__SalePrice']",
                "[class*='SalePrice']"
            ]:
                try:
                    sale_elem = element.find_element(By.CSS_SELECTOR, selector)
                    sale_price = clean_price(sale_elem.text.strip())
                    if sale_price:
                        break
                except:
                    pass

            # Get link
            link = None
            try:
                link_elem = element.find_element(By.TAG_NAME, "a")
                link = link_elem.get_attribute("href")
            except:
                pass

            unit_volume, unit_type = extract_unit(name)

            return {
                "product_name": name,
                "selling_price": sale_price if sale_price else price,
                "original_price": price if sale_price else None,
                "discount_percent": None,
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
        # Extract from URL pattern: /category-name--cXXX
        parts = url.split('/')[-1].split('--')[0]
        return parts.replace("-", " ").title() if parts else None


def main():
    """Run scraper standalone."""
    with WinMartScraper(headless=True) as scraper:
        print(f"\nStarting {scraper.store_name} scraper...")

        df = scraper.scrape_all()  # Scrape all categories
        print(f"\nTotal: {len(df)} products scraped")

        if not df.empty:
            print(df.head())
            filepath = scraper.save()
            print(f"\nSaved to: {filepath}")
        else:
            print("\nNo products found!")


if __name__ == "__main__":
    main()
