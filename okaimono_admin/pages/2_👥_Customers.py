
import streamlit as st
import pandas as pd
import os
import sys
import plotly.express as px

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="顧客属性管理システム", page_icon="👥", layout="wide")

st.title("👥 顧客属性管理システム")

# データの取得
customers, _, _, _, _ = load_data()

# --- サイドバー：詳細検索・フィルタリング ---
st.sidebar.header("🔍 属性検索・絞り込み")
genders = ["すべて"] + list(customers["性別"].unique())
selected_gender = st.sidebar.selectbox("性別", genders)
generations = ["すべて"] + list(customers["世代"].unique())
selected_gen = st.sidebar.selectbox("世代", generations)
search_term = st.sidebar.text_input("名前・住所・メモで検索", "")

# フィルタリング実行
df = customers.copy()
if selected_gender != "すべて":
    df = df[df["性別"] == selected_gender]
if selected_gen != "すべて":
    df = df[df["世代"] == selected_gen]
if search_term:
    df = df[
        df["顧客名"].str.contains(search_term, na=False) | 
        df["住所"].str.contains(search_term, na=False) |
        df["メモ"].str.contains(search_term, na=False)
    ]

# --- メイン画面：レイアウト ---
col_list, col_detail = st.columns([1.2, 1])

with col_list:
    st.subheader("📋 顧客一覧")
    display_df = df[["ID顧客", "顧客名", "性別", "世代", "フラグ"]]
    selected = st.dataframe(
        display_df, 
        use_container_width=True, 
        on_select="rerun", 
        selection_mode="single-row"
    )

with col_detail:
    st.subheader("📄 顧客プロフィール")
    
    if len(selected.selection.rows) > 0:
        row_idx = selected.selection.rows[0]
        customer_info = df.iloc[row_idx]
        
        with st.container(border=True):
            st.write(f"### {customer_info['顧客名']} ({customer_info['性別']}/{customer_info['世代']})")
            st.write(f"**ID:** `{customer_info['ID顧客']}` | **フラグ:** `{customer_info['フラグ']}`")
            st.divider()
            
            st.write(f"**📧 Email:** {customer_info['Email']}")
            st.write(f"**📞 電話:** {customer_info['電話番号']}")
            st.write(f"**🏠 住所:** {customer_info['住所']}")
            st.divider()
            
            st.write("**📝 担当者メモ**")
            st.info(customer_info["メモ"] if customer_info["メモ"] else "メモはありません。")
            
            st.caption(f"作成: {customer_info['作成日時']} / 最終更新: {customer_info['編集日時']}")
    else:
        st.write("一覧から顧客を選択してください。")

# 統計グラフ
st.divider()
col_chart1, col_chart2 = st.columns(2)
with col_chart1:
    gen_counts = df["世代"].value_counts().reset_index()
    st.plotly_chart(px.bar(gen_counts, x="世代", y="count", title="世代別分布"), use_container_width=True)
with col_chart2:
    sex_counts = df["性別"].value_counts().reset_index()
    st.plotly_chart(px.pie(sex_counts, values="count", names="性別", title="性別割合"), use_container_width=True)
