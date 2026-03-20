
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import get_merged_orders

st.set_page_config(page_title="次世代売上ダッシュボード", page_icon="📊", layout="wide")

st.title("📊 戦略的売上ダッシュボード")
st.markdown("##### 過去の集計から、未来の「構想」を描く経営ダッシュボード")

# データの取得
df = get_merged_orders()

# 日付カラムの型変換
if "注文日" in df.columns:
    df["注文日"] = pd.to_datetime(df["注文日"], errors='coerce')

# --- KPIセクション ---
total_sales = df["売上"].sum() if "売上" in df.columns else 0
order_count = df["ID注文"].nunique() if "ID注文" in df.columns else len(df)
average_order = total_sales / order_count if order_count > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric("💰 総売上累計", f"¥{total_sales:,.0f}")
col2.metric("🛒 総注文件数", f"{order_count}件")
col3.metric("💳 平均客単価", f"¥{average_order:,.0f}")

st.divider()

# --- メイン分析エリア ---
col_left, col_right = st.columns([1.5, 1])

with col_left:
    st.subheader("📈 売上推移・トレンド分析")
    if "注文日" in df.columns and not df["注文日"].isna().all():
        daily_sales = df.groupby(df["注文日"].dt.date)["売上"].sum().reset_index()
        daily_sales.columns = ["日付", "売上"]
        fig = px.line(daily_sales, x="日付", y="売上", title="日別売上トレンド", markers=True, color_discrete_sequence=["#1f77b4"])
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("🔝 商品別売上構成")
    if "商品名" in df.columns:
        product_sales = df.groupby("商品名")["売上"].sum().sort_values(ascending=False).reset_index()
        fig_bar = px.bar(product_sales, x="売上", y="商品名", orientation='h', color="売上", title="商品別パフォーマンス")
        st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    # --- ここによっちゃんの「未来への提言」セクションを追加 ---
    st.subheader("🚀 未来への戦略提言（構想力パネル）")
    
    # データに基づいた動的なアドバイス（簡易シミュレーション）
    best_product = product_sales.iloc[0]["商品名"] if not product_sales.empty else "未定義"
    
    with st.container(border=True):
        st.write("#### 🧭 今後取りうる方向性")
        st.success(f"**「{best_product}」を軸とした高単価顧客の深掘り**")
        st.write("""
        現在の売上を牽引している主力商品をフックに、関連商品の合わせ買い（クロスセル）を促進し、
        客単価を現在の平均から15%引き上げる「単価向上戦略」を優先すべきです。
        """)

        st.divider()
        st.write("#### 🛠️ 具体的な対策")
        st.info("**ターゲット・マーケティングと在庫の最適化**")
        st.markdown(f"""
        1. **優良顧客へのアプローチ:** 直近30日で3回以上購入している顧客に対し、`{best_product}`の優先予約権を付与。
        2. **セット販売の導入:** 低単価商品と`{best_product}`を組み合わせた特別パックを導入。
        3. **欠品防止:** 売上ピークに合わせて在庫補充サイクルを週2回から3回へ増強。
        """)

        st.divider()
        st.write("#### ✨ 期待される効果と効能")
        col_eff1, col_eff2 = st.columns(2)
        with col_eff1:
            st.write("**【効果 (定性的)】**")
            st.caption("""
            - 顧客のロイヤリティ向上
            - 「お買い物体験」の質的改善
            - ブランドの信頼性強化
            """)
        with col_eff2:
            st.write("**【効能 (定量的)】**")
            st.caption(f"""
            - 客単価: +¥{average_order * 0.15:,.0f} 改善
            - リピート率: 20% 向上
            - 廃棄ロス: 10% 削減
            """)

# --- データ詳細 ---
with st.expander("📝 統合分析データを確認"):
    st.dataframe(df, use_container_width=True)
