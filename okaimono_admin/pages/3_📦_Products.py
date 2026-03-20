
import streamlit as st
import pandas as pd
import os
import sys

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="商品管理", page_icon="📦", layout="wide")

st.title("📦 商品管理")

# データの取得
_, products, _, _, _ = load_data()

# 価格フィルタリング
st.subheader("💰 価格でフィルタリング")
max_price = int(products["単価"].max())
selected_price = st.slider("最大単価", 0, max_price, max_price)

filtered_df = products[products["単価"] <= selected_price]

# 統計
st.info(f"該当する商品数: {len(filtered_df)}種類")

# データ表示
st.dataframe(filtered_df, use_container_width=True)
