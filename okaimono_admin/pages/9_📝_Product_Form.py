
import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, save_products

st.set_page_config(page_title="高度な商品管理フォーム", page_icon="📦", layout="wide")

st.title("📝 高度な商品管理フォーム")

# データの取得
_, products, _, _, _ = load_data()

# セッション状態で選択中のIDを管理
if "selected_prod_id" not in st.session_state:
    st.session_state.selected_prod_id = products["IDT商品"].iloc[0] if not products.empty else None

# モード切替
mode = st.radio("操作を選択してください", ["既存商品の編集", "新規商品の登録"], horizontal=True)

if mode == "既存商品の編集":
    st.subheader("🛠️ 商品情報の更新・ログ管理")
    
    # 選択肢の作成
    prod_options = products.apply(lambda r: f"{r['IDT商品']}: {r['商品名']}", axis=1).tolist()
    
    # インデックス検索
    try:
        current_val = [opt for opt in prod_options if opt.startswith(st.session_state.selected_prod_id)][0]
        default_index = prod_options.index(current_val)
    except:
        default_index = 0
    
    selected_prod_str = st.selectbox("編集したい商品を選択してください", prod_options, index=default_index)
    prod_id = selected_prod_str.split(":")[0]
    st.session_state.selected_prod_id = prod_id
    
    # データの抽出
    prod_data = products[products["IDT商品"] == prod_id].iloc[0]
    
    with st.form("edit_prod_form", clear_on_submit=False):
        st.write(f"### 🆔 {prod_id} の詳細編集")
        
        tab1, tab2 = st.tabs(["📋 商品基本情報", "📜 ログ・詳細メモ"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("📦 商品名", value=str(prod_data.get("商品名", "")))
                new_price = st.number_input("💰 単価", min_value=0, value=int(prod_data.get("単価", 0)))
            with col2:
                new_flag = st.selectbox("🚩 フラグ", ["通常", "特売", "新商品", "在庫限定"], 
                                       index=["通常", "特売", "新商品", "在庫限定"].index(prod_data.get("フラグ", "通常")))
                new_image = st.text_input("🖼️ 商品画像URL", value=str(prod_data.get("商品画像", "")))
        
        with tab2:
            st.write("**🕰️ 登録・更新ログ**")
            col_log1, col_log2 = st.columns(2)
            with col_log1:
                st.text_input("🕒 作成日時", value=str(prod_data.get("作成日時", "")), disabled=True)
                st.text_input("👤 初期入力者Email", value=str(prod_data.get("初期入力者Email", "")), disabled=True)
            with col_log2:
                st.text_input("🔄 最終編集日時 (自動更新)", value=str(prod_data.get("編集日時", "")), disabled=True)
                new_last_editor = st.text_input("👤 最終編集者Email", value=str(prod_data.get("最終編集者Email", "")))
            
            st.divider()
            st.write("**📜 商品詳細・特記事項（長文対応メモ）**")
            new_long_memo = st.text_area("商品の特徴や注意事項など", value=str(prod_data.get("詳細メモ", "")), height=200)
        
        submitted = st.form_submit_button("💾 商品情報を保存する", use_container_width=True)
        
        if submitted:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # データの更新
            products.loc[products["IDT商品"] == prod_id, 
                        ["商品名", "単価", "商品画像", "編集日時", "最終編集者Email", "フラグ", "詳細メモ"]] = \
                        [new_name, new_price, new_image, now, new_last_editor, new_flag, new_long_memo]
            
            save_products(products)
            st.success(f"ID: {prod_id} の商品情報を更新しました！")
            st.balloons()
            st.rerun()

else:
    st.subheader("➕ 商品の新規登録")
    
    with st.form("new_prod_form"):
        try:
            existing_ids = products["IDT商品"].str.replace("PROD", "").astype(int)
            next_id = f"PROD{existing_ids.max() + 1:03}"
        except:
            next_id = "PROD001"
            
        st.write(f"**新規発行ID:** `{next_id}`")
        
        col_new1, col_new2 = st.columns(2)
        with col_new1:
            name = st.text_input("📦 商品名（必須）")
            price = st.number_input("💰 単価", min_value=0, value=0)
        with col_new2:
            flag = st.selectbox("🚩 フラグ", ["通常", "特売", "新商品", "在庫限定"])
            editor_email = st.text_input("👤 入力者Email", value="admin@example.com")
            
        st.divider()
        st.write("**📜 商品詳細・特記事項（長文メモ）**")
        long_memo = st.text_area("商品の詳細な説明を入力")
        
        submitted = st.form_submit_button("✨ この内容で商品登録を行う", use_container_width=True)
        
        if submitted:
            if name:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_row = {
                    "IDT商品": next_id, "商品名": name, "単価": price, "商品画像": "",
                    "作成日時": now, "編集日時": now, 
                    "初期入力者Email": editor_email, "最終編集者Email": editor_email,
                    "フラグ": flag, "詳細メモ": long_memo
                }
                new_df = pd.concat([products, pd.DataFrame([new_row])], ignore_index=True)
                save_products(new_df)
                st.session_state.selected_prod_id = next_id
                st.success(f"新しく {name} を登録しました！")
                st.balloons()
                st.rerun()
            else:
                st.error("「商品名」は必須項目です。")

st.divider()
st.info("💡 登録・編集した内容は、左メニューの『商品管理』や『注文登録フォーム』に即座に反映されます。")
