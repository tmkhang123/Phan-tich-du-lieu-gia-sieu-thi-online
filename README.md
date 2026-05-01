# Phân tích dữ liệu giá siêu thị online
## Ứng dụng Machine Learning trong phân loại sản phẩm và dự đoán giá

## Mục tiêu

1. **Thu thập dữ liệu giá** từ 3 siêu thị online: Bách Hóa Xanh, WinMart, KingFoodMart
2. **Chuẩn hóa và ghép nối sản phẩm** cùng loại giữa các siêu thị bằng Fuzzy Matching + Union-Find
3. **Phân tích khám phá dữ liệu (EDA):** so sánh giá, phân tích khuyến mãi, xác định siêu thị rẻ nhất theo danh mục
4. **Ứng dụng Machine Learning:** phân nhóm sản phẩm, phân loại phân khúc giá, dự đoán giá

---

## Dữ liệu

| Siêu thị | Số sản phẩm | Phương thức scrape |
|----------|-------------|-------------------|
| Bách Hóa Xanh | 3,432 | Selenium |
| WinMart | 3,432 | REST API |
| KingFoodMart | 6,294 | REST API |
| **Tổng** | **13,158** | |

- **17 danh mục** sản phẩm sau khi chuẩn hóa
- **166 sản phẩm** khớp được cả 3 siêu thị (dùng để so sánh giá trực tiếp)
- Khoảng **40%** sản phẩm có khuyến mãi

---

## Cấu trúc thư mục

```
bao_cao_khdl/
├── data/
│   ├── raw/                              # Dữ liệu crawl gốc (CSV theo ngày)
│   └── processed/
│       ├── all_products_cleaned.csv      # 13,158 sản phẩm đã làm sạch
│       └── price_comparison_wide.csv     # 166 sản phẩm khớp 3 siêu thị
├── notebooks/
│   ├── 01_data_cleaning.ipynb            # Làm sạch dữ liệu + fuzzy matching
│   ├── 02_eda_visualization.ipynb        # EDA + trực quan hóa
│   ├── 03_ml_model.ipynb                 # Huấn luyện mô hình ML
│   └── 04_conclusion.ipynb               # Kết luận và đánh giá
├── models/
│   ├── product_clusterer.joblib          # Phân nhóm sản phẩm (KMeans)
│   ├── price_classifier.joblib           # Phân loại phân khúc giá (RandomForest)
│   ├── price_regressor.joblib            # Dự đoán giá (RandomForest)
│   ├── cheapest_store_classifier.joblib  # Dự đoán siêu thị rẻ nhất
│   ├── label_encoder_category.joblib
│   ├── label_encoder_store.joblib
│   └── scaler.joblib
├── scrapers/
│   ├── base_scraper.py                   # Abstract base class
│   ├── bachhoaxanh_scraper.py            # Selenium scraper
│   ├── winmart_api_scraper.py            # API scraper
│   ├── kingfoodmart_api_scraper.py       # API scraper
│   └── utils.py                          # Tiện ích dùng chung
├── check_matching_quality.py             # Kiểm tra chất lượng matching
├── requirements.txt
└── README.md
```

---

## Cài đặt

### Cách 1: Conda (khuyến nghị)

```bash
conda create -n KHDL python=3.10 -y
conda activate KHDL
pip install -r requirements.txt
```

### Cách 2: pip + venv

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

---

## Chạy project

```bash
# Kích hoạt môi trường
conda activate KHDL

# Mở Jupyter Notebook
jupyter notebook
```

Chạy lần lượt các notebook theo thứ tự:

| Thứ tự | Notebook | Nội dung |
|--------|----------|----------|
| 1 | `01_data_cleaning.ipynb` | Làm sạch dữ liệu, chuẩn hóa danh mục, fuzzy matching |
| 2 | `02_eda_visualization.ipynb` | Phân tích và trực quan hóa |
| 3 | `03_ml_model.ipynb` | Huấn luyện và đánh giá mô hình ML |
| 4 | `04_conclusion.ipynb` | Kết luận và nhận xét tổng hợp |

---

## Mô hình Machine Learning

| Mô hình | Thuật toán | Mục tiêu |
|---------|-----------|----------|
| Clustering | KMeans (k=4) | Phân nhóm: Budget / Standard / Premium / Deal |
| Classification | Random Forest | Phân loại phân khúc giá (budget / mid / premium) |
| Regression | Random Forest | Dự đoán giá bán sản phẩm |
| Store Classifier | Random Forest | Dự đoán siêu thị có giá rẻ nhất |

---

## Ghép nối sản phẩm (Matching)

- **Chuẩn hóa tên:** loại bỏ ký tự đặc biệt, chuẩn hóa khoảng trắng, thông tin đóng gói
- **Fuzzy matching** với rapidfuzz, ngưỡng tương đồng ≥ 80%
- **Union-Find** để gom nhóm sản phẩm liên quan
- **Kiểm tra chất lượng:** chạy `python check_matching_quality.py`

---

## Công nghệ sử dụng

- **Scraping:** selenium, requests
- **Xử lý dữ liệu:** pandas, numpy, rapidfuzz
- **Trực quan hóa:** matplotlib, seaborn
- **Machine Learning:** scikit-learn, joblib
- **Môi trường:** Jupyter Notebook, Python 3.10

---

## Tác giả

- **tmkhang123** — [GitHub](https://github.com/tmkhang123)
