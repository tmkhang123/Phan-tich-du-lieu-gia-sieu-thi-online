# So Sanh Gia Sieu Thi

Du an phan tich va so sanh gia san pham giua 3 sieu thi: **Bach Hoa Xanh**, **WinMart**, **KingFoodMart**.

## Cau truc thu muc

```
bao_cao_khdl/
├── data/
│   ├── raw/                    # Du lieu crawl goc
│   └── processed/              # Du lieu da xu ly
├── notebooks/
│   └── 01_data_cleaning.ipynb  # Lam sach va matching san pham
├── requirements.txt
└── README.md
```

## Cai dat

### Cach 1: Su dung Conda (khuyen nghi)

```bash
# Tao moi truong ao
conda create -n KHDL python=3.10 -y
conda activate KHDL

# Cai dat thu vien
pip install -r requirements.txt
```

### Cach 2: Su dung pip

```bash
# Tao moi truong ao
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Cai dat thu vien
pip install -r requirements.txt
```

## Chay project

1. **Kich hoat moi truong ao:**
   ```bash
   conda activate KHDL
   ```

2. **Mo Jupyter Notebook:**
   ```bash
   jupyter notebook
   ```

3. **Chay notebook theo thu tu:**
   - `01_data_cleaning.ipynb` - Lam sach du lieu va matching san pham

## Du lieu

- **Bach Hoa Xanh**: ~5,000 san pham
- **WinMart**: ~5,000 san pham  
- **KingFoodMart**: ~3,000 san pham

Du lieu duoc crawl va luu trong thu muc `data/raw/`.

## Matching san pham

Su dung **fuzzy matching** (rapidfuzz) de tim san pham giong nhau giua cac sieu thi:
- Chuan hoa ten san pham (loai bo thung, loc, hop, quy cach...)
- So sanh do tuong dong >= 85%
- Gom nhom san pham tuong dong bang Union-Find

## Tac gia

- [Ten cua ban]
