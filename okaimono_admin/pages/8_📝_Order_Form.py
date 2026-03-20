
import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, save_orders

st.set_page_config(page_title="高度な注文・中間テーブル管理", page_icon="📝", layout="wide")

st.title("📝 注文・中間テーブル登録フォーム")
st.markdown("##### 「詳細注文テーブル」を介した、商品と注文の確実な紐付け")

# データの取得
customers, products, orders, order_details, staff = load_data()

# --- セッション状態：詳細注文（中間テーブル）のデータ管理 ---
if "order_details_buffer" not in st.session_state:
    st.session_state.order_details_buffer = []

def clear_buffer():
    st.session_state.order_details_buffer = []

# 現在のバッファから総合計を計算
current_details_df = pd.DataFrame(st.session_state.order_details_buffer)
grand_total = current_details_df["小計"].sum() if not current_details_df.empty else 0

# --- メイン画面：レイアウト ---
col_left, col_right = st.columns([1, 1.2])

with col_left:
    st.subheader("🛒 1. 注文ヘッダー情報")
    
    with st.container(border=True):
        # 顧客と社員を選択
        cust_options = customers.apply(lambda r: f"{r['ID顧客']}: {r['顧客名']}", axis=1).tolist()
        selected_cust = st.selectbox("👤 顧客を選択", cust_options)
        
        staff_options = staff.apply(lambda r: f"{r['ID社員']}: {r['社員名']}", axis=1).tolist()
        selected_staff = st.selectbox("🤵 担当社員を選択", staff_options)
        
        order_date = st.date_input("🕒 注文日", datetime.now())
        
        # 総合計金額の表示
        st.divider()
        st.write("💰 **本日の総合計金額**")
        st.title(f"¥{grand_total:,.0f}")
        st.caption("※右側の『詳細注文テーブル』の小計を合算したものです。")

    # 確定ボタン（バッファがある時のみ表示）
    if st.session_state.order_details_buffer:
        if st.button("✅ 注文を確定する（CSV保存）", type="primary", use_container_width=True):
            try:
                # 注文ID採番
                existing_ids = orders["ID注文"].str.replace("ORD", "").astype(int)
                next_order_id = f"ORD{existing_ids.max() + 1:04}"
            except:
                next_order_id = "ORD0001"
            
            # 詳細注文データの作成
            new_details_to_save = []
            try:
                existing_detail_ids = order_details["IDT注文詳細"].str.replace("DET", "").astype(int)
                next_det_num = existing_detail_ids.max() + 1
            except:
                next_det_num = 1
            
            for item in st.session_state.order_details_buffer:
                new_details_to_save.append({
                    "IDT注文詳細": f"DET{next_det_num:05}",
                    "IDT注文": next_order_id,
                    "IDT商品": item["IDT商品"],
                    "個数": item["個数"],
                    "単価": item["単価"],
                    "小計": item["小計"]
                })
                next_det_num += 1
            
            # ヘッダーレコード作成
            new_order_row = {
                "ID注文": next_order_id,
                "ID顧客": selected_cust.split(":")[0],
                "ID社員": selected_staff.split(":")[0],
                "作成日時、編集日時、初期入力者Email、最終編集者Email、フラグ、メモ": "",
                "注文日": order_date.strftime("%Y-%m-%d"),
                " 合計金額": grand_total,
                "備考": f"アイテム数: {len(new_details_to_save)}"
            }
            
            # 保存
            updated_orders = pd.concat([orders, pd.DataFrame([new_order_row])], ignore_index=True)
            updated_details = pd.concat([order_details, pd.DataFrame(new_details_to_save)], ignore_index=True)
            save_orders(updated_orders, updated_details)
            
            st.success(f"注文 {next_order_id} を確定しました！")
            st.balloons()
            clear_buffer()
            st.rerun()

with col_right:
    st.subheader("📄 2. 詳細注文テーブル（中間テーブル）")
    
    # --- 商品追加セクション（単価と数量による計算） ---
    with st.container(border=True):
        st.write("➕ **明細の追加**")
        
        # 1. 商品の選択
        prod_options = products.apply(lambda r: f"{r['IDT商品']}: {r['商品名']}", axis=1).tolist()
        selected_prod_str = st.selectbox("📦 商品を選択してください", prod_options)
        
        # 2. 最新単価の取得
        target_prod_id = selected_prod_str.split(":")[0]
        current_unit_price = int(products[products["IDT商品"] == target_prod_id]["単価"].iloc[0])
        current_prod_name = products[products["IDT商品"] == target_prod_id]["商品名"].iloc[0]
        
        col_price, col_qty = st.columns(2)
        with col_price:
            st.write(f"**単価:** ¥{current_unit_price:,.0f}")
        with col_qty:
            qty = st.number_input("🔢 数量を入力", min_value=1, value=1)
        
        # 3. 小計の算出
        subtotal = current_unit_price * qty
        st.write(f"💡 **小計計算: ¥{current_unit_price:,.0f} × {qty} ＝ ¥{subtotal:,.0f}**")
        
        if st.button("📥 詳細テーブルに追加する", use_container_width=True):
            item = {
                "IDT商品": target_prod_id,
                "商品名": current_prod_name,
                "単価": current_unit_price,
                "個数": qty,
                "小計": subtotal
            }
            st.session_state.order_details_buffer.append(item)
            st.toast(f"{current_prod_name} を追加しました")
            st.rerun()

    # --- 詳細リストの表示 ---
    st.write("**📝 現在の詳細明細リスト**")
    if st.session_state.order_details_buffer:
        display_buffer_df = pd.DataFrame(st.session_state.order_details_buffer)
        # カラム順を整理して表示
        st.table(display_buffer_df[["IDT商品", "商品名", "単価", "個数", "小計"]])
        
        if st.button("🗑️ 詳細をすべてリセット"):
            clear_buffer()
            st.rerun()
    else:
        st.info("詳細明細がまだありません。上のフォームから追加してください。")

st.divider()
st.info("💡 1.商品を選択 2.数量を入力 3.小計を確認 4.反映 というステップで、詳細注文テーブル（中間テーブル）が構成されます。")
