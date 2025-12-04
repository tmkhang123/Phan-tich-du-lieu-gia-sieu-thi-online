"""
KingFoodMart scraper.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import re
from scrapers.utils import scroll_to_bottom


def get_driver():
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    try:
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)
    except:
        return webdriver.Chrome(options=options)


def extract_price(text):
    """Extract price from product card text."""
    # Find all numbers with commas/dots (e.g., 15.000, 49.000)
    pattern = r'(\d{1,3}(?:[.,]\d{3})+)'
    matches = re.findall(pattern, text)

    if matches:
        # First match is usually the sale price
        price_str = matches[0].replace('.', '').replace(',', '')
        try:
            return int(price_str)
        except:
            return None
    return None


def scrape_category(driver, category_url, category_name):
    """Scrape products from one category."""
    print(f"\n  [{category_name}]")

    try:
        driver.get(category_url)
        time.sleep(3)

        # Click "Xem thêm sản phẩm" button until no more
        print(f"    Loading all products...", end='', flush=True)
        click_count = 0
        max_clicks = 20
        prev_product_count = 0

        while click_count < max_clicks:
            try:
                # Count products before click
                current_products = len(driver.find_elements(By.CSS_SELECTOR, "div[class*='product']"))

                # Check if products stopped increasing
                if click_count > 0 and current_products == prev_product_count:
                    break

                prev_product_count = current_products

                # Scroll down to bottom
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)

                # Find "Xem thêm sản phẩm" button (must be visible and at bottom)
                buttons = driver.find_elements(By.XPATH, "//button[contains(., 'Xem thêm')]")

                # Find the visible button at the bottom
                button_found = False
                for btn in buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                        time.sleep(0.5)
                        driver.execute_script("arguments[0].click();", btn)
                        button_found = True
                        break

                if not button_found:
                    break

                click_count += 1
                print(".", end='', flush=True)
                time.sleep(1.5)

            except:
                break

        print()
        if click_count > 0:
            print(f"    Clicked 'Xem thêm' {click_count} times")

        # Find product cards
        product_cards = driver.find_elements(By.CSS_SELECTOR, "div[class*='product']")
        print(f"    Found {len(product_cards)} products")

        products = []

        for card in product_cards:
            try:
                # Get full text
                full_text = card.text.strip()
                if not full_text:
                    continue

                # Product name (h3 tag)
                try:
                    name_elem = card.find_element(By.TAG_NAME, "h3")
                    name = name_elem.text.strip()
                except:
                    name = None

                # Price (extract from full text)
                price = extract_price(full_text)

                # Product URL
                try:
                    link = card.find_element(By.TAG_NAME, "a")
                    product_url = link.get_attribute("href")
                except:
                    product_url = None

                # Only add if has name and price
                if name and price:
                    products.append({
                        'product_name': name,
                        'selling_price': price,
                        'original_price': None,
                        'discount_percent': None,
                        'unit_volume': None,
                        'unit_type': None,
                        'url': product_url,
                        'category': category_name,
                    })

            except Exception as e:
                continue

        print(f"    Extracted {len(products)} valid products")
        return products

    except Exception as e:
        print(f"    Error: {str(e)}")
        return []


def scrape_all_kingfoodmart():
    """Scrape all KingFoodMart categories."""
    print("\n=== KingFoodMart Scraper ===\n")

    # Load categories
    categories_file = Path(__file__).parent.parent / 'data' / 'raw' / 'kingfoodmart_categories.txt'
    with open(categories_file, 'r', encoding='utf-8') as f:
        category_urls = [line.strip() for line in f if line.strip()]

    print(f"Found {len(category_urls)} categories to scrape\n")

    driver = get_driver()
    all_products = []

    try:
        print("=== Scraping categories ===")

        for i, url in enumerate(category_urls, 1):
            category_name = url.replace('https://kingfoodmart.com/', '')
            print(f"[{i}/{len(category_urls)}] {category_name}")

            products = scrape_category(driver, url, category_name)
            all_products.extend(products)

            print(f"    Total products so far: {len(all_products)}")
            time.sleep(2)

        print(f"\n=== Scraping Complete ===")
        print(f"  Total products: {len(all_products)}")

        # Save to CSV
        if all_products:
            df = pd.DataFrame(all_products)

            output_file = Path(__file__).parent.parent / 'data' / 'raw' / 'kingfoodmart_products.csv'
            df.to_csv(output_file, index=False, encoding='utf-8-sig')

            print(f"\n  Saved to: {output_file}")
            print(f"\n  Summary:")
            print(f"    Total products: {len(df)}")
            print(f"    Categories: {df['category'].nunique()}")
            print(f"    Price range: {df['selling_price'].min():,} - {df['selling_price'].max():,} VND")

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_all_kingfoodmart()
