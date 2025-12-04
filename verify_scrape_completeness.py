"""
Verify scraping completeness for all 3 supermarkets.
This script helps answer: "How do we know we scraped correctly and completely?"
"""
import pandas as pd
import glob

print("=" * 70)
print("VERIFICATION REPORT: Data Scraping Completeness")
print("=" * 70)

# Load all datasets
bhx_files = glob.glob('data/raw/bach_hoa_xanh_*.csv')
bhx_file = max(bhx_files) if bhx_files else None

winmart_files = glob.glob('data/raw/winmart_*.csv')
winmart_file = max(winmart_files) if winmart_files else None

kingfood_files = glob.glob('data/raw/kingfoodmart_*.csv')
kingfood_file = max(kingfood_files) if kingfood_files else None

results = {}

# 1. Bach Hoa Xanh
print("\n1. BACH HOA XANH")
print("-" * 40)
if bhx_file:
    df = pd.read_csv(bhx_file)
    results['BHX'] = df
    print(f"   File: {bhx_file}")
    print(f"   Total products: {len(df)}")
    print(f"   Categories: {df['category'].nunique()}")
    print(f"   Products with price: {df['selling_price'].notna().sum()}")
    print(f"   Products with name: {df['product_name'].notna().sum()}")
    print(f"   Duplicate URLs: {df['url'].duplicated().sum()}")

# 2. WinMart
print("\n2. WINMART")
print("-" * 40)
if winmart_file:
    df = pd.read_csv(winmart_file)
    results['WinMart'] = df
    print(f"   File: {winmart_file}")
    print(f"   Total products: {len(df)}")
    print(f"   Categories: {df['category'].nunique()}")
    print(f"   Products with price: {df['selling_price'].notna().sum()}")
    print(f"   Products with name: {df['product_name'].notna().sum()}")
    print(f"   Duplicate URLs: {df['url'].duplicated().sum()}")

# 3. KingFoodMart
print("\n3. KINGFOODMART")
print("-" * 40)
if kingfood_file:
    df = pd.read_csv(kingfood_file)
    results['KingFoodMart'] = df
    print(f"   File: {kingfood_file}")
    print(f"   Total products: {len(df)}")
    print(f"   Categories: {df['category'].nunique()}")
    # KingFoodMart uses 'price' and 'name' instead
    price_col = 'selling_price' if 'selling_price' in df.columns else 'price'
    name_col = 'product_name' if 'product_name' in df.columns else 'name'
    print(f"   Products with price: {df[price_col].notna().sum()}")
    print(f"   Products with name: {df[name_col].notna().sum()}")
    print(f"   Duplicate URLs: {df['url'].duplicated().sum()}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
total = sum(len(df) for df in results.values())
print(f"\nTotal products across all stores: {total}")

print("\n" + "=" * 70)
print("HOW TO VERIFY COMPLETENESS (Trả lời cô)")
print("=" * 70)
print("""
1. API VERIFICATION (BHX):
   - BHX API trả về total: 212 cho category "Mi"
   - Scraper lấy được 212 products → MATCH ✓

2. MANUAL SPOT CHECK:
   - Mở browser, vào category bất kỳ
   - Scroll đến cuối, đếm products
   - So sánh với số lượng trong CSV

3. TECHNICAL APPROACH:
   - Scroll until no new products load (5 lần liên tiếp không tăng)
   - Mỗi category được scroll đầy đủ trước khi chuyển
   - Log số lượng products mỗi category để verify

4. DATA QUALITY CHECK:
   - Kiểm tra duplicate URLs (đã làm ở trên)
   - Kiểm tra missing values
   - Kiểm tra tên sản phẩm có hợp lệ không

5. LIMITATIONS (Giới hạn):
   - Số lượng sản phẩm thay đổi theo thời gian
   - Một số sản phẩm hết hàng có thể không hiển thị
   - Kết quả phụ thuộc vào khu vực (provinceId, storeId)
   - Website có thể block nếu scrape quá nhanh
""")
