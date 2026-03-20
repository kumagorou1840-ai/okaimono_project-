
import streamlit as st
import pandas as pd
import os
import sys

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import get_merged_orders, load_data

st.set_page_config(page_title="統合注文履歴システム", page_icon="🛍️", layout="wide")

st.title("🛍️ 統合注文履歴システム")
st.markdown("##### 「注文（顧客×社員）」と「商品（個数×単価）」の中間テーブルとしての統合履歴")

# 統合データの取得
df = get_merged_orders()
_, products, _, _, staff = load_data()

# 日付カラムの型変換
if "注文日" in df.columns:
    df["注文日"] = pd.to_datetime(df["注文日"])

# --- サイドバー：詳細検索・絞り込み ---
st.sidebar.header("🔍 取引の絞り込み")

# 1. 顧客で絞り込む
customer_list = ["すべて"] + list(df["顧客名"].unique())
selected_customer = st.sidebar.selectbox("顧客名から探す", customer_list)

# 2. 社員で絞り込む
# 社員名がdfにない場合はID社員でマージ
if "社員名" not in df.columns:
    df = pd.merge(df, staff[["ID社員", "社員名"]], on="ID社員", how="left")

staff_list = ["すべて"] + list(df["社員名"].unique())
selected_staff = st.sidebar.selectbox("担当社員から探す", staff_list)

# 3. 商品で絞り込む
product_list = ["すべて"] + list(df["商品名"].unique())
selected_product = st.sidebar.selectbox("商品名から探す", product_list)

# フィルタリング実行
filtered_df = df.copy()
if selected_customer != "すべて":
    filtered_df = filtered_df[filtered_df["顧客名"] == selected_customer]
if selected_staff != "すべて":
    filtered_df = filtered_df[filtered_df["社員名"] == selected_staff]
if selected_product != "すべて":
    filtered_df = filtered_df[filtered_df["商品名"] == selected_product]

# --- メイン表示 ---
st.subheader("📋 取引明細一覧")

# 表示用カラムの選定（スッキリと整理）
# 「注文」と「商品」を繋ぐ中間テーブルとしての本領発揮
display_cols = [
    "ID注文", "注文日", "顧客名", "社員名", "商品名", "単価_details", "個数", "売上"
]
# 実際のカラム名に合わせて調整
available_cols = [c for c in display_cols if c in filtered_df.columns]

st.info(f"該当する取引件数: {len(filtered_df)}件")

# データの表示
st.dataframe(
    filtered_df[available_cols].sort_values("注文日", ascending=False), 
    use_container_width=True, 
    hide_index=True
)

# --- 簡易集計 ---
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("💰 総取引額", f"¥{filtered_df['売上'].sum():,.0f}")
with col2:
    st.metric("🛒 取引商品数", f"{filtered_df['個数'].sum()}個")
with col3:
    st.metric("🛍️ ユニーク注文数", f"{filtered_df['ID注文'].nunique()}件")
