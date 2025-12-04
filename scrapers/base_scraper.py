"""
Base scraper class with common functionality.
"""

from abc import ABC, abstractmethod
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import os
from .utils import get_driver, clean_price, extract_unit, get_timestamp


class BaseScraper(ABC):
    """Abstract base class for supermarket scrapers."""

    def __init__(self, store_name, headless=True):
        self.store_name = store_name
        self.driver = get_driver(headless=headless)
        self.products = []

    @abstractmethod
    def get_category_urls(self):
        """Return list of category URLs to scrape."""
        pass

    @abstractmethod
    def scrape_category(self, url):
        """Scrape products from a category page."""
        pass

    def scrape_all(self, max_categories=None):
        """Scrape all categories and return DataFrame."""
        categories = self.get_category_urls()

        if max_categories:
            categories = categories[:max_categories]

        print(f"\n[{self.store_name}] Scraping {len(categories)} categories")

        for i, url in enumerate(categories, 1):
            print(f"  [{i}/{len(categories)}] {url}")
            try:
                products = self.scrape_category(url)
                self.products.extend(products)
                time.sleep(2)
            except Exception as e:
                print(f"    Error: {str(e)[:80]}")
                continue

        print(f"  Total: {len(self.products)} products")
        return self.to_dataframe()

    def to_dataframe(self):
        """Convert products list to pandas DataFrame."""
        if not self.products:
            return pd.DataFrame()

        df = pd.DataFrame(self.products)
        df['scraped_at'] = get_timestamp()
        df['store'] = self.store_name
        return df

    def save(self, output_dir='data/raw'):
        """Save scraped data to CSV."""
        df = self.to_dataframe()
        if df.empty:
            print(f"  No data to save")
            return

        os.makedirs(output_dir, exist_ok=True)
        filename = f"{self.store_name.lower().replace(' ', '_')}_{get_timestamp()}.csv"
        filepath = os.path.join(output_dir, filename)

        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"  Saved: {filepath}")
        return filepath

    def close(self):
        """Close WebDriver."""
        if self.driver:
            self.driver.quit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
