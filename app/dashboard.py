"""
Dashboard so sanh gia sieu thi online
Streamlit app de tra cuu va so sanh gia giua Bach Hoa Xanh, WinMart, KingFoodMart
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# Config
st.set_page_config(
    page_title="So sanh gia sieu thi",
    page_icon="🛒",
    layout="wide"
)

# Load data
@st.cache_data
def load_data():
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    df_path = os.path.join(base_path, 'data', 'processed', 'all_products_cleaned.csv')
    compare_path = os.path.join(base_path, 'data', 'processed', 'price_comparison_wide.csv')

    df = pd.read_csv(df_path) if os.path.exists(df_path) else pd.DataFrame()
    df_compare = pd.read_csv(compare_path) if os.path.exists(compare_path) else pd.DataFrame()

    return df, df_compare

df, df_compare = load_data()

# Sidebar
st.sidebar.title("Menu")
page = st.sidebar.radio("Chon trang:", [
    "Tong quan",
    "Tim kiem san pham",
    "So sanh gia",
    "Goi y mua hang",
    "Phan tich khuyen mai"
])

# Colors
colors = {'Bach Hoa Xanh': '#2ecc71', 'WinMart': '#e74c3c', 'KingFoodMart': '#3498db'}

# =====================
# TRANG TONG QUAN
# =====================
if page == "Tong quan":
    st.title("Tong quan du lieu")

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tong san pham", f"{len(df):,}")
    col2.metric("Danh muc", f"{df['category'].nunique()}")
    col3.metric("Brands", f"{df['brand'].nunique()}")
    col4.metric("SP so sanh duoc", f"{len(df_compare):,}")

    st.markdown("---")

    # Phan bo theo store
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("So luong SP theo sieu thi")
        store_counts = df['store'].value_counts()
        fig = px.bar(x=store_counts.index, y=store_counts.values,
                     color=store_counts.index,
                     color_discrete_map=colors)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="So luong")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Gia trung binh")
        avg_price = df.groupby('store')['selling_price'].mean()
        fig = px.bar(x=avg_price.index, y=avg_price.values,
                     color=avg_price.index,
                     color_discrete_map=colors)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="VND")
        st.plotly_chart(fig, use_container_width=True)

    # Phan bo gia
    st.subheader("Phan bo gia theo sieu thi")
    fig = px.box(df[df['selling_price'] < df['selling_price'].quantile(0.95)],
                 x='store', y='selling_price', color='store',
                 color_discrete_map=colors)
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Gia (VND)")
    st.plotly_chart(fig, use_container_width=True)

# =====================
# TRANG TIM KIEM
# =====================
elif page == "Tim kiem san pham":
    st.title("Tim kiem san pham")

    # Search
    search = st.text_input("Nhap ten san pham:")

    col1, col2 = st.columns(2)
    with col1:
        category = st.selectbox("Danh muc:", ["Tat ca"] + sorted(df['category'].dropna().unique().tolist()))
    with col2:
        store = st.selectbox("Sieu thi:", ["Tat ca"] + sorted(df['store'].unique().tolist()))

    # Filter
    df_filtered = df.copy()

    if search:
        df_filtered = df_filtered[df_filtered['product_name'].str.contains(search, case=False, na=False)]
    if category != "Tat ca":
        df_filtered = df_filtered[df_filtered['category'] == category]
    if store != "Tat ca":
        df_filtered = df_filtered[df_filtered['store'] == store]

    # Sort
    sort_by = st.radio("Sap xep theo:", ["Gia thap -> cao", "Gia cao -> thap", "Khuyen mai"], horizontal=True)

    if sort_by == "Gia thap -> cao":
        df_filtered = df_filtered.sort_values('selling_price')
    elif sort_by == "Gia cao -> thap":
        df_filtered = df_filtered.sort_values('selling_price', ascending=False)
    else:
        df_filtered = df_filtered.sort_values('discount_percent', ascending=False)

    # Results
    st.write(f"Tim thay: {len(df_filtered):,} san pham")

    # Display
    if len(df_filtered) > 0:
        display_cols = ['product_name', 'selling_price', 'original_price', 'discount_percent', 'store', 'category']
        display_cols = [c for c in display_cols if c in df_filtered.columns]

        st.dataframe(
            df_filtered[display_cols].head(100),
            column_config={
                "product_name": "San pham",
                "selling_price": st.column_config.NumberColumn("Gia ban", format="%d VND"),
                "original_price": st.column_config.NumberColumn("Gia goc", format="%d VND"),
                "discount_percent": st.column_config.NumberColumn("Giam %", format="%.0f%%"),
                "store": "Sieu thi",
                "category": "Danh muc"
            },
            hide_index=True,
            use_container_width=True
        )

# =====================
# TRANG SO SANH GIA
# =====================
elif page == "So sanh gia":
    st.title("So sanh gia giua cac sieu thi")

    if len(df_compare) > 0:
        # Filter
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Danh muc:", ["Tat ca"] + sorted(df_compare['category'].dropna().unique().tolist()))
        with col2:
            min_diff = st.slider("Chenh lech toi thieu (%):", 0, 50, 10)

        df_comp_filtered = df_compare.copy()
        if category != "Tat ca":
            df_comp_filtered = df_comp_filtered[df_comp_filtered['category'] == category]
        if 'price_diff_pct' in df_comp_filtered.columns:
            df_comp_filtered = df_comp_filtered[df_comp_filtered['price_diff_pct'] >= min_diff]

        st.write(f"Tim thay: {len(df_comp_filtered):,} san pham")

        # Thong ke sieu thi re nhat
        if 'cheapest_store' in df_comp_filtered.columns:
            st.subheader("Sieu thi re nhat")
            cheapest_counts = df_comp_filtered['cheapest_store'].value_counts()

            col1, col2 = st.columns(2)
            with col1:
                fig = px.pie(values=cheapest_counts.values, names=cheapest_counts.index,
                             color=cheapest_counts.index, color_discrete_map=colors)
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                for store, count in cheapest_counts.items():
                    pct = count / len(df_comp_filtered) * 100
                    st.write(f"**{store}**: {count} SP ({pct:.1f}%)")

        # Bang so sanh
        st.subheader("Chi tiet so sanh")

        # Tinh max_price va price_diff neu chua co
        stores = ['Bach Hoa Xanh', 'WinMart', 'KingFoodMart']
        existing_stores = [s for s in stores if s in df_comp_filtered.columns]
        if 'max_price' not in df_comp_filtered.columns:
            df_comp_filtered['max_price'] = df_comp_filtered[existing_stores].max(axis=1)
        if 'price_diff' not in df_comp_filtered.columns:
            df_comp_filtered['price_diff'] = df_comp_filtered['max_price'] - df_comp_filtered['min_price']

        display_cols = ['product_name', 'category', 'cheapest_store', 'min_price', 'max_price', 'price_diff', 'price_diff_pct']
        display_cols = [c for c in display_cols if c in df_comp_filtered.columns]

        st.dataframe(
            df_comp_filtered[display_cols].sort_values('price_diff_pct', ascending=False).head(50),
            column_config={
                "product_name": "San pham",
                "category": "Danh muc",
                "cheapest_store": "Re nhat",
                "min_price": st.column_config.NumberColumn("Gia thap", format="%d"),
                "max_price": st.column_config.NumberColumn("Gia cao", format="%d"),
                "price_diff": st.column_config.NumberColumn("Chenh lech", format="%d"),
                "price_diff_pct": st.column_config.NumberColumn("Chenh lech %", format="%.1f%%")
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.warning("Chua co du lieu so sanh. Chay notebook 03_ml_model.ipynb truoc.")

# =====================
# TRANG GOI Y
# =====================
elif page == "Goi y mua hang":
    st.title("Goi y mua hang theo danh muc")

    if len(df_compare) > 0 and 'cheapest_store' in df_compare.columns:
        # Thong ke theo danh muc
        cheap_by_cat = df_compare.groupby('category')['cheapest_store'].value_counts().unstack(fill_value=0)
        cheap_by_cat['total'] = cheap_by_cat.sum(axis=1)
        cheap_by_cat = cheap_by_cat[cheap_by_cat['total'] >= 3].copy()

        stores = ['Bach Hoa Xanh', 'WinMart', 'KingFoodMart']
        existing = [s for s in stores if s in cheap_by_cat.columns]
        cheap_by_cat['best_store'] = cheap_by_cat[existing].idxmax(axis=1)
        cheap_by_cat = cheap_by_cat.sort_values('total', ascending=False)

        # Hien thi goi y
        st.subheader("Nen mua o dau?")

        for cat in cheap_by_cat.index[:15]:
            row = cheap_by_cat.loc[cat]
            best = row['best_store']
            total = int(row['total'])
            win = int(row[best])
            pct = win / total * 100

            color = colors.get(best, '#333')
            st.markdown(f"**{cat}**: <span style='color:{color}'>{best}</span> ({win}/{total} SP re nhat - {pct:.0f}%)", unsafe_allow_html=True)

        # Bieu do
        st.subheader("Bieu do goi y")
        fig = px.bar(cheap_by_cat.head(10)[existing],
                     orientation='h',
                     color_discrete_map=colors,
                     barmode='stack')
        fig.update_layout(yaxis_title="", xaxis_title="So SP re nhat", legend_title="Sieu thi")
        st.plotly_chart(fig, use_container_width=True)

        # Thong tin khuyen mai
        st.subheader("Thong tin khuyen mai theo gio")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### Bach Hoa Xanh")
            st.markdown("""
            - **Ca**: 10h -20%, 16h -40%
            - **Thit**: 18h -40%
            - **Rau la**: 19h30 -40%
            - Sau 21h: rau 5k/kg
            """)

        with col2:
            st.markdown("### WinMart")
            st.markdown("""
            - **Hoi vien WIN**: -20% rau WinEco, thit MEATDeli
            - **Sau 18h**: Rau cu -40%
            - Dang ky hoi vien mien phi
            """)

        with col3:
            st.markdown("### KingFoodMart")
            st.markdown("""
            - It khuyen mai theo gio
            - Gia co dinh thap
            - Deal 6h-16h T2-T6
            """)
    else:
        st.warning("Chua co du lieu. Chay notebooks truoc.")

# =====================
# TRANG KHUYEN MAI
# =====================
elif page == "Phan tich khuyen mai":
    st.title("Phan tich khuyen mai")

    if 'discount_percent' in df.columns:
        df['has_discount'] = df['discount_percent'] > 0

        # Ty le KM theo store
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Ty le san pham khuyen mai")
            promo_rate = df.groupby('store')['has_discount'].mean() * 100
            fig = px.bar(x=promo_rate.index, y=promo_rate.values,
                         color=promo_rate.index, color_discrete_map=colors)
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="%")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Muc giam trung binh")
            df_promo = df[df['has_discount']]
            avg_disc = df_promo.groupby('store')['discount_percent'].mean()
            fig = px.bar(x=avg_disc.index, y=avg_disc.values,
                         color=avg_disc.index, color_discrete_map=colors)
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="%")
            st.plotly_chart(fig, use_container_width=True)

        # Top SP khuyen mai
        st.subheader("Top san pham khuyen mai hom nay")

        store_filter = st.selectbox("Loc theo sieu thi:", ["Tat ca"] + list(df['store'].unique()))

        df_promo_display = df[df['has_discount']].copy()
        if store_filter != "Tat ca":
            df_promo_display = df_promo_display[df_promo_display['store'] == store_filter]

        df_promo_display = df_promo_display.sort_values('discount_percent', ascending=False)

        display_cols = ['product_name', 'selling_price', 'original_price', 'discount_percent', 'store', 'category']
        display_cols = [c for c in display_cols if c in df_promo_display.columns]

        st.dataframe(
            df_promo_display[display_cols].head(50),
            column_config={
                "product_name": "San pham",
                "selling_price": st.column_config.NumberColumn("Gia ban", format="%d VND"),
                "original_price": st.column_config.NumberColumn("Gia goc", format="%d VND"),
                "discount_percent": st.column_config.NumberColumn("Giam %", format="%.0f%%"),
                "store": "Sieu thi",
                "category": "Danh muc"
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.warning("Khong co du lieu khuyen mai")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Du an KHDL**")
st.sidebar.markdown("So sanh gia sieu thi online")
