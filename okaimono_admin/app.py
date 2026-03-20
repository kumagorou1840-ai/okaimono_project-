
import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="お買い物モデル管理アプリ",
    page_icon="🛒",
    layout="wide",
)

st.title("🛒✨ お買い物モデル管理アプリ (V3)")
st.markdown("""
### ようこそ、お買い物モデル管理システムへ！
このアプリでは、店舗の売上データ、顧客データ、商品在庫をリアルタイムに可視化し、分析することができます。

**主な機能:**
*   **📊 ダッシュボード:** 売上KPIやトレンドの確認
*   **👥 顧客管理:** 顧客情報の一覧と検索
*   **📦 商品管理:** 商品カタログと価格管理
*   **🛒 注文管理:** 注文履歴の追跡

左のサイドバーから各機能へ移動してください。
""")

# サイドバーに現在のデータのステータスを表示
from utils.data_loader import load_data
customers, products, orders, _, staff = load_data()

st.sidebar.info(f"📊 **データステータス**\n"
               f"- 顧客数: {len(customers)}名\n"
               f"- 商品数: {len(products)}種類\n"
               f"- 社員数: {len(staff)}名\n"
               f"- 総注文数: {len(orders)}件")
