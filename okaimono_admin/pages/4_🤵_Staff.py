
import streamlit as st
import pandas as pd
import os
import sys
import plotly.express as px

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="社員属性管理システム", page_icon="🤵", layout="wide")

st.title("🤵 社員属性管理システム")

# データの取得
_, _, _, _, staff = load_data()

# --- サイドバー：詳細検索・フィルタリング ---
st.sidebar.header("🔍 社員検索・絞り込み")
depts = ["すべて"] + list(staff["部署"].unique())
selected_dept = st.sidebar.selectbox("部署", depts)
genders = ["すべて"] + list(staff["性別"].unique())
selected_gender = st.sidebar.selectbox("性別", genders)
search_term = st.sidebar.text_input("名前・役職・メモで検索", "")

# フィルタリング実行
df = staff.copy()
if selected_dept != "すべて":
    df = df[df["部署"] == selected_dept]
if selected_gender != "すべて":
    df = df[df["性別"] == selected_gender]
if search_term:
    df = df[
        df["社員名"].str.contains(search_term, na=False) | 
        df["役職"].str.contains(search_term, na=False) |
        df["詳細メモ"].str.contains(search_term, na=False)
    ]

# --- メイン画面：レイアウト ---
col_list, col_detail = st.columns([1.2, 1])

with col_list:
    st.subheader("📋 社員一覧")
    display_df = df[["ID社員", "社員名", "部署", "役職", "フラグ"]]
    selected = st.dataframe(
        display_df, 
        use_container_width=True, 
        on_select="rerun", 
        selection_mode="single-row"
    )

with col_detail:
    st.subheader("📄 社員プロフィール")
    
    if len(selected.selection.rows) > 0:
        row_idx = selected.selection.rows[0]
        staff_info = df.iloc[row_idx]
        
        with st.container(border=True):
            icon = "👨‍💼" if staff_info['性別'] == "男性" else "👩‍💼" if staff_info['性別'] == "女性" else "👤"
            st.write(f"### {icon} {staff_info['社員名']} ({staff_info['役職']})")
            st.write(f"**部署:** {staff_info['部署']} | **フラグ:** `{staff_info['フラグ']}`")
            st.divider()
            
            st.write(f"**📧 Email:** {staff_info['Email']}")
            st.write(f"**📞 電話:** {staff_info['電話番号']}")
            st.write(f"**🎂 属性:** {staff_info['性別']} / {staff_info['世代']}")
            st.divider()
            
            st.write("**📝 特記事項**")
            st.write(staff_info["詳細メモ"] if staff_info["詳細メモ"] else "特記事項はありません。")
            st.divider()
            
            st.caption(f"最終更新: {staff_info['編集日時']} (by {staff_info['最終編集者Email']})")
    else:
        st.write("一覧から社員を選択してください。")

# 統計
st.divider()
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(px.pie(df["部署"].value_counts().reset_index(), values="count", names="部署", title="部署別割合"), use_container_width=True)
with col2:
    st.plotly_chart(px.bar(df["世代"].value_counts().reset_index(), x="世代", y="count", title="世代別分布"), use_container_width=True)
