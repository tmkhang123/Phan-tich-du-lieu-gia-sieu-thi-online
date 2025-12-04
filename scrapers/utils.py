"""
Shared utilities for web scraping.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
from datetime import datetime


def get_driver(headless=True, chromedriver_path=None):
    """Create and return configured Chrome WebDriver.

    Args:
        headless: Run browser in headless mode (no GUI)
        chromedriver_path: Path to chromedriver.exe (default: 'd:/bao_cao_khdl/chromedriver.exe')
    """
    import os

    options = Options()
    if headless:
        options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # Use local chromedriver.exe only
    if chromedriver_path is None:
        chromedriver_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'chromedriver.exe')

    if not os.path.exists(chromedriver_path):
        raise FileNotFoundError(f"ChromeDriver not found at: {chromedriver_path}\nPlease download from: https://googlechromelabs.github.io/chrome-for-testing/")

    print(f"  Using ChromeDriver: {chromedriver_path}")
    service = Service(chromedriver_path)
    return webdriver.Chrome(service=service, options=options)


def clean_price(price_text):
    """Extract numeric price from string."""
    if not price_text:
        return None

    # Split by common separators (slash, newline, etc)
    # Take only the first part (before unit like /300g)
    price_part = price_text.split('/')[0].split('\n')[0]

    # Remove dots and commas, extract numbers
    numbers = re.findall(r'\d+', price_part.replace('.', '').replace(',', ''))
    return int(''.join(numbers)) if numbers else None


def extract_unit(product_name):
    """Extract quantity and unit from product name."""
    patterns = [
        (r'(\d+(?:\.\d+)?)\s*l(?:ít|it|itre)?(?:\s|$)', 'L', 1000),
        (r'(\d+)\s*ml(?:\s|$)', 'ml', 1),
        (r'(\d+(?:\.\d+)?)\s*kg(?:\s|$)', 'kg', 1000),
        (r'(\d+)\s*g(?:ram)?(?:\s|$)', 'g', 1),
        (r'lốc\s*(\d+).*?(\d+)\s*ml', 'ml', None),
        (r'hộp\s*(\d+).*?(\d+)\s*ml', 'ml', None),
        (r'chai\s*(\d+)\s*ml', 'ml', 1),
        (r'lon\s*(\d+)\s*ml', 'ml', 1),
    ]

    for pattern, unit, multiplier in patterns:
        match = re.search(pattern, product_name.lower())
        if match:
            if len(match.groups()) == 2:
                qty = int(match.group(1))
                volume = int(match.group(2))
                return qty * volume, unit
            else:
                value = float(match.group(1))
                if multiplier and value < 100:
                    return int(value * multiplier), 'ml' if unit == 'L' else 'g'
                return int(value), unit

    return None, None


def get_timestamp():
    """Return current timestamp string."""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def scroll_to_bottom(driver, pause_time=2):
    """Scroll to page bottom to trigger lazy loading."""
    last_height = driver.execute_script("return document.body.scrollHeight")

    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause_time)
        new_height = driver.execute_script("return document.body.scrollHeight")

        if new_height == last_height:
            break
        last_height = new_height


def safe_find_element(element, by, selector, default=''):
    """Safely find element and return text or default."""
    try:
        return element.find_element(by, selector).text.strip()
    except:
        return default


def safe_get_attribute(element, by, selector, attribute, default=''):
    """Safely get element attribute or default."""
    try:
        return element.find_element(by, selector).get_attribute(attribute)
    except:
        return default
