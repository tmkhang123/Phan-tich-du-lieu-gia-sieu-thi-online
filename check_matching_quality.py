"""
Script kiem tra chat luong matching
Chay doc lap de khong lam roi notebook
"""
import pandas as pd
import sys

# Set encoding cho Windows terminal
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load data
df_all = pd.read_csv('data/processed/all_products_cleaned.csv')
price_wide = pd.read_csv('data/processed/price_comparison_wide.csv')

df_comp = df_all[df_all['is_comparable']].copy()

print("=" * 80)
print("KIEM TRA CHAT LUONG MATCHING")
print("=" * 80)

# 1. CHECK: Category consistency
print("\n1. CATEGORY CONSISTENCY:")
multi_cat_groups = []
for group in df_comp['match_group'].unique():
    group_df = df_comp[df_comp['match_group'] == group]
    if group_df['category'].nunique() > 1:
        multi_cat_groups.append(group)

print(f"   So nhom co nhieu category: {len(multi_cat_groups)}")
if len(multi_cat_groups) > 0:
    print(f"   CANH BAO: Co {len(multi_cat_groups)} nhom khac category!")
    for g in multi_cat_groups[:5]:
        print(f"\n   Nhom {g}:")
        group_df = df_comp[df_comp['match_group'] == g][['product_name', 'category', 'store']]
        for _, row in group_df.iterrows():
            print(f"     [{row['store']}] {row['product_name'][:50]} | {row['category']}")
else:
    print("   OK: Tat ca nhom deu cung category!")

# 2. CHECK: Price difference
print("\n" + "=" * 80)
print("\n2. PRICE DIFFERENCE:")
high_diff = price_wide[price_wide['price_diff_pct'] > 30].sort_values('price_diff_pct', ascending=False)
print(f"   So nhom co chenh lech gia >30%: {len(high_diff)}")

if len(high_diff) > 0:
    print(f"\n   Top 10 chenh lech cao nhat:")
    for _, row in high_diff.head(10).iterrows():
        print(f"   - {row['product_name'][:50]}")
        print(f"     BHX: {row['Bach Hoa Xanh']:,.0f}d | WM: {row['WinMart']:,.0f}d | KFM: {row['KingFoodMart']:,.0f}d")
        print(f"     Diff: {row['price_diff_pct']}%")

# 3. CHECK: Volume consistency
print("\n" + "=" * 80)
print("\n3. VOLUME CONSISTENCY:")
volume_issues = []
for group in df_comp['match_group'].unique():
    group_df = df_comp[df_comp['match_group'] == group]
    volumes = group_df['normalized_ml_g'].dropna().unique()
    if len(volumes) > 1:
        volume_issues.append((group, volumes))

print(f"   So nhom co nhieu volume khac nhau: {len(volume_issues)}")
if len(volume_issues) > 0:
    print(f"   CANH BAO: Co {len(volume_issues)} nhom co volume khac nhau!")
    for g, vols in volume_issues[:5]:
        print(f"\n   Nhom {g}: {vols}")
        group_df = df_comp[df_comp['match_group'] == g][['product_name', 'normalized_ml_g', 'store']]
        for _, row in group_df.iterrows():
            print(f"     [{row['store']}] {row['product_name'][:50]} | {row['normalized_ml_g']}")
else:
    print("   OK: Tat ca nhom deu cung volume (hoac khong co volume)!")

# 4. SUMMARY
print("\n" + "=" * 80)
print("\nTONG KET:")
print(f"  - Tong nhom: {df_comp['match_group'].nunique()}")
print(f"  - Nhom 3-store: {len(price_wide)}")
print(f"  - Nhom sai category: {len(multi_cat_groups)}")
print(f"  - Nhom chenh lech gia >30%: {len(high_diff)}")
print(f"  - Nhom sai volume: {len(volume_issues)}")

if len(multi_cat_groups) == 0 and len(volume_issues) == 0:
    print("\n  OK: CHAT LUONG MATCHING TOT!")
else:
    print("\n  CANH BAO: Can xem xet lai matching!")

