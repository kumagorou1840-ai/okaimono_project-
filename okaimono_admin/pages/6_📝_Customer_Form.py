
import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, save_customers

st.set_page_config(page_title="高度な顧客管理フォーム", page_icon="📝", layout="wide")

st.title("📝 高度な顧客管理フォーム")

# データの取得
customers, _, _, _, _ = load_data()

# セッション状態で選択中のIDを管理
if "selected_cust_id" not in st.session_state:
    st.session_state.selected_cust_id = customers["ID顧客"].iloc[0] if not customers.empty else None

# モード切替
mode = st.radio("操作を選択してください", ["既存顧客の編集・属性入力", "新規顧客の登録"], horizontal=True)

if mode == "既存顧客の編集・属性入力":
    st.subheader("🛠️ 詳細情報の更新・ログ管理")
    
    # 選択肢
    customer_options = customers.apply(lambda r: f"{r['ID顧客']}: {r['顧客名']}", axis=1).tolist()
    
    # インデックス検索
    try:
        current_val = [opt for opt in customer_options if opt.startswith(st.session_state.selected_cust_id)][0]
        default_index = customer_options.index(current_val)
    except:
        default_index = 0
    
    selected_customer_str = st.selectbox("編集したい顧客を選択してください", customer_options, index=default_index)
    cust_id = selected_customer_str.split(":")[0]
    st.session_state.selected_cust_id = cust_id
    
    # データの抽出
    cust_data = customers[customers["ID顧客"] == cust_id].iloc[0]
    
    with st.form("edit_form", clear_on_submit=False):
        st.write(f"### 🆔 {cust_id} の詳細編集")
        
        # 基本情報と管理情報のタブ分け
        tab1, tab2 = st.tabs(["📋 基本・属性情報", "📜 ログ・詳細メモ"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("👤 顧客名", value=str(cust_data.get("顧客名", "")))
                new_address = st.text_input("🏠 住所", value=str(cust_data.get("住所", "")))
                new_phone = st.text_input("📞 電話番号", value=str(cust_data.get("電話番号", "")))
                new_email = st.text_input("📧 Email", value=str(cust_data.get("Email", "")))
            
            with col2:
                new_gender = st.selectbox("👤 性別", ["男性", "女性", "回答しない"], 
                                        index=["男性", "女性", "回答しない"].index(cust_data.get("性別", "回答しない")))
                new_gen = st.selectbox("🎂 世代", ["10代", "20代", "30代", "40代", "50代以上"], 
                                      index=["10代", "20代", "30代", "40代", "50代以上"].index(cust_data.get("世代", "20代")))
                new_flag = st.selectbox("🚩 フラグ", ["通常", "重要", "要注意"], 
                                       index=["通常", "重要", "要注意"].index(cust_data.get("フラグ", "通常")))
                new_memo = st.text_input("📝 簡易メモ", value=str(cust_data.get("メモ", "")))

        with tab2:
            st.write("**🕰️ 登録・更新ログ**")
            col_log1, col_log2 = st.columns(2)
            with col_log1:
                st.text_input("🕒 作成日時", value=str(cust_data.get("作成日時", "")), disabled=True)
                st.text_input("👤 初期入力者Email", value=str(cust_data.get("初期入力者Email", "")), disabled=True)
            with col_log2:
                st.text_input("🔄 最終編集日時 (自動更新)", value=str(cust_data.get("編集日時", "")), disabled=True)
                new_last_editor = st.text_input("👤 最終編集者Email", value=str(cust_data.get("最終編集者Email", "")))
            
            st.divider()
            st.write("**📜 詳細メモ（長文対応）**")
            new_long_memo = st.text_area("面談履歴や特記事項など", value=str(cust_data.get("詳細メモ", "")), height=200)
        
        submitted = st.form_submit_button("💾 すべての変更を保存する", use_container_width=True)
        
        if submitted:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # データの更新
            customers.loc[customers["ID顧客"] == cust_id, 
                         ["顧客名", "住所", "電話番号", "Email", "性別", "世代", "フラグ", "メモ", "編集日時", "最終編集者Email", "詳細メモ"]] = \
                         [new_name, new_address, new_phone, new_email, new_gender, new_gen, new_flag, new_memo, now, new_last_editor, new_long_memo]
            
            save_customers(customers)
            st.success(f"ID: {cust_id} の詳細情報を更新しました！（更新日時: {now}）")
            st.balloons()
            st.rerun()

else:
    st.subheader("➕ 高度な新規登録")
    
    with st.form("new_customer_form"):
        try:
            existing_ids = customers["ID顧客"].str.replace("CUST", "").astype(int)
            next_id = f"CUST{existing_ids.max() + 1:03}"
        except:
            next_id = "CUST001"
            
        st.write(f"**新規発行ID:** `{next_id}`")
        
        col_new1, col_new2 = st.columns(2)
        with col_new1:
            name = st.text_input("👤 顧客名（必須）")
            address = st.text_input("🏠 住所（必須）")
            email = st.text_input("📧 Email")
        with col_new2:
            phone = st.text_input("📞 電話番号")
            gender = st.selectbox("👤 性別", ["男性", "女性", "回答しない"])
            generation = st.selectbox("🎂 世代", ["10代", "20代", "30代", "40代", "50代以上"])

        st.divider()
        st.write("**📜 管理・属性設定**")
        col_new3, col_new4 = st.columns(2)
        with col_new3:
            flag = st.selectbox("🚩 フラグ", ["通常", "重要", "要注意"])
            memo = st.text_input("📝 簡易メモ")
        with col_new4:
            editor_email = st.text_input("👤 入力者Email", value="admin@example.com")
            
        long_memo = st.text_area("📜 詳細メモ（長文）")
        
        submitted = st.form_submit_button("✨ この内容で高度な新規登録を行う", use_container_width=True)
        
        if submitted:
            if name and address:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_row = {
                    "ID顧客": next_id, "顧客名": name, "住所": address, "電話番号": phone,
                    "Email": email, "性別": gender, "世代": generation, "フラグ": flag, "メモ": memo,
                    "作成日時": now, "編集日時": now, "初期入力者Email": editor_email, "最終編集者Email": editor_email,
                    "詳細メモ": long_memo
                }
                new_df = pd.concat([customers, pd.DataFrame([new_row])], ignore_index=True)
                save_customers(new_df)
                st.session_state.selected_cust_id = next_id
                st.success(f"新しく {name} さんを詳細情報付きで登録しました！")
                st.balloons()
                st.rerun()
            else:
                st.error("「顧客名」と「住所」は必須です。")
