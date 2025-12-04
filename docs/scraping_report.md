# Báo Cáo Thu Thập Dữ Liệu (Web Scraping)

## 1. Tổng Quan

Dự án thu thập dữ liệu sản phẩm từ 3 siêu thị online tại Việt Nam:
- **Bách Hóa Xanh** (bachhoaxanh.com)
- **WinMart** (winmart.vn)
- **KingFoodMart** (kingfoodmart.com)

### Kết quả tổng hợp:

| Siêu thị | Số sản phẩm | Số danh mục | URL trùng lặp |
|----------|-------------|-------------|---------------|
| Bách Hóa Xanh | 3,608 | 147 | 188 |
| WinMart | 5,178 | 92* | 2,008 |
| KingFoodMart | 4,766 | 15 | 144 |
| **Tổng** | **13,552** | | |

*WinMart: 92 categories thực tế (3,169 trong CSV do lỗi ghi category từ product URL)

## 2. Công Nghệ Sử Dụng

### 2.1 Selenium WebDriver
- **Mục đích**: Tự động hóa browser để xử lý JavaScript và lazy loading
- **Lý do**: Các website siêu thị sử dụng JavaScript để load sản phẩm động, không thể dùng requests/BeautifulSoup đơn thuần
- **Cách dùng**: Mở Chrome browser, điều khiển scroll, click, đợi trang load

### 2.2 BeautifulSoup
- **Mục đích**: Parse HTML sau khi Selenium đã load xong trang
- **Lý do**: Selenium lấy HTML, BeautifulSoup giúp extract data dễ dàng hơn với CSS selectors
- **So sánh với Selenium**: BeautifulSoup không chạy JavaScript, chỉ parse HTML tĩnh

### 2.3 So sánh Selenium vs BeautifulSoup/Requests

| Tiêu chí | Requests + BeautifulSoup | Selenium |
|----------|--------------------------|----------|
| Tốc độ | Rất nhanh | Chậm hơn |
| JavaScript | Không hỗ trợ | Hỗ trợ đầy đủ |
| Lazy Loading | Không xử lý được | Xử lý được qua scroll |
| Tài nguyên | Nhẹ | Nặng (cần browser) |
| Phù hợp | Trang tĩnh | Trang động (SPA, React, Vue) |

## 3. Kỹ Thuật Scraping Từng Siêu Thị

### 3.1 Bách Hóa Xanh

**Đặc điểm website:**
- Sử dụng lazy loading (scroll để load thêm sản phẩm)
- CSS selector: `div.box_product`
- API backend: `https://apibhx.tgdd.vn/Category/AjaxProduct` (có bảo vệ)

**Kỹ thuật scraping:**
```python
# Scroll từ từ để trigger lazy loading
while no_change_count < 5:
    driver.execute_script("window.scrollBy(0, 800);")
    time.sleep(2)

    # Scroll lên/xuống để trigger thêm
    driver.execute_script("window.scrollBy(0, -200);")
    time.sleep(1)
    driver.execute_script("window.scrollBy(0, 400);")
    time.sleep(2)
```

**Verification:**
- API trả về `total: 212` cho category "Mì"
- Scraper lấy được 212 sản phẩm → **Khớp 100%**

### 3.2 WinMart

**Đặc điểm website:**
- Sử dụng styled-components (class names động)
- CSS selector: `[class*='product-card-two__Card']`

**Kỹ thuật scraping:**
- Scroll đến cuối trang
- Dùng partial class selector để tìm product cards

**Lưu ý:**
- Có lỗi trong quá trình scrape: cột `category` bị ghi sai thành tên sản phẩm
- Cần fix trong bước data cleaning

### 3.3 KingFoodMart

**Đặc điểm website:**
- Sử dụng button "Xem thêm sản phẩm" để load thêm
- CSS selector: `div[class*='product']`

**Kỹ thuật scraping:**
```python
# Click button "Xem thêm" cho đến khi không còn
while True:
    buttons = driver.find_elements(By.XPATH, "//button[contains(., 'Xem thêm')]")
    if not buttons:
        break
    driver.execute_script("arguments[0].click();", buttons[0])
    time.sleep(2)
```

## 4. Kiểm Tra Độ Chính Xác

### 4.1 Phương pháp kiểm tra

1. **API Verification (BHX):**
   - So sánh số lượng từ API với số lượng scrape được
   - Kết quả: Khớp 100%

2. **Manual Spot Check:**
   - Mở browser, vào category bất kỳ
   - Scroll đến cuối, đếm sản phẩm
   - So sánh với số lượng trong CSV

3. **Technical Approach:**
   - Scroll cho đến khi 5 lần liên tiếp không có sản phẩm mới
   - Log số lượng mỗi category để verify

4. **Data Quality Check:**
   - Kiểm tra duplicate URLs
   - Kiểm tra missing values
   - Kiểm tra tên sản phẩm hợp lệ

### 4.2 Giới hạn

- Số lượng sản phẩm thay đổi theo thời gian (hàng mới, hết hàng)
- Kết quả phụ thuộc vào khu vực giao hàng (provinceId, storeId)
- Website có thể block nếu scrape quá nhanh
- Một số sản phẩm hết hàng có thể không hiển thị

## 5. Cấu Trúc Dữ Liệu

### Các cột dữ liệu:

| Cột | Mô tả |
|-----|-------|
| product_name | Tên sản phẩm |
| selling_price | Giá bán (VNĐ) |
| original_price | Giá gốc (nếu có khuyến mãi) |
| discount_percent | Phần trăm giảm giá |
| unit_volume | Khối lượng/thể tích |
| unit_type | Đơn vị (g, kg, ml, L...) |
| url | Link sản phẩm |
| category | Danh mục |
| scraped_at | Thời điểm scrape |
| store | Tên siêu thị |

## 6. Kết Luận

- Thu thập thành công **13,552 sản phẩm** từ 3 siêu thị
- Sử dụng Selenium để xử lý JavaScript và lazy loading
- Dữ liệu cần được clean trước khi phân tích (fix category WinMart, loại bỏ duplicates)
