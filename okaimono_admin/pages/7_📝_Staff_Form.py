
import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# utilsフォルダを読み込めるようにパスを追加
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, save_staff

st.set_page_config(page_title="高度な社員管理フォーム", page_icon="🤵", layout="wide")

st.title("📝 高度な社員管理フォーム")

# データの取得
_, _, _, _, staff = load_data()

# セッション状態で選択中のIDを管理
if "selected_staff_id" not in st.session_state:
    st.session_state.selected_staff_id = staff["ID社員"].iloc[0] if not staff.empty else None

# モード切替
mode = st.radio("操作を選択してください", ["既存社員の編集・属性入力", "新規社員の登録"], horizontal=True)

if mode == "既存社員の編集・属性入力":
    st.subheader("🛠️ 詳細情報の更新・ログ管理")
    
    # 選択肢
    staff_options = staff.apply(lambda r: f"{r['ID社員']}: {r['社員名']}", axis=1).tolist()
    
    # インデックス検索
    try:
        current_val = [opt for opt in staff_options if opt.startswith(st.session_state.selected_staff_id)][0]
        default_index = staff_options.index(current_val)
    except:
        default_index = 0
    
    selected_staff_str = st.selectbox("編集したい社員を選択してください", staff_options, index=default_index)
    staff_id = selected_staff_str.split(":")[0]
    st.session_state.selected_staff_id = staff_id
    
    # データの抽出
    staff_data = staff[staff["ID社員"] == staff_id].iloc[0]
    
    with st.form("edit_staff_form", clear_on_submit=False):
        st.write(f"### 🆔 {staff_id} の詳細編集")
        
        tab1, tab2 = st.tabs(["📋 基本・職能属性", "📜 ログ・長文メモ"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("👤 社員名", value=str(staff_data.get("社員名", "")))
                new_dept = st.selectbox("🏢 部署", ["営業部", "店舗運営部", "商品企画部", "総務部"], 
                                      index=["営業部", "店舗運営部", "商品企画部", "総務部"].index(staff_data.get("部署", "営業部")))
                new_pos = st.text_input("🎖️ 役職", value=str(staff_data.get("役職", "")))
                new_phone = st.text_input("📞 電話番号", value=str(staff_data.get("電話番号", "")))
                new_email = st.text_input("📧 社員Email", value=str(staff_data.get("Email", "")))
            
            with col2:
                new_gender = st.selectbox("👤 性別", ["男性", "女性", "回答しない"], 
                                        index=["男性", "女性", "回答しない"].index(staff_data.get("性別", "回答しない")))
                new_gen = st.selectbox("🎂 世代", ["10代", "20代", "30代", "40代", "50代以上"], 
                                      index=["10代", "20代", "30代", "40代", "50代以上"].index(staff_data.get("世代", "20代")))
                new_flag = st.selectbox("🚩 フラグ", ["通常", "重要", "要注意"], 
                                       index=["通常", "重要", "要注意"].index(staff_data.get("フラグ", "通常")))

        with tab2:
            st.write("**🕰️ 登録・更新ログ**")
            col_log1, col_log2 = st.columns(2)
            with col_log1:
                st.text_input("🕒 作成日時", value=str(staff_data.get("作成日時", "")), disabled=True)
                st.text_input("👤 初期入力者Email", value=str(staff_data.get("初期入力者Email", "")), disabled=True)
            with col_log2:
                st.text_input("🔄 最終編集日時 (自動更新)", value=str(staff_data.get("編集日時", "")), disabled=True)
                new_last_editor = st.text_input("👤 最終編集者Email", value=str(staff_data.get("最終編集者Email", "")))
            
            st.divider()
            st.write("**📜 社員詳細・特記事項（長文対応メモ）**")
            new_long_memo = st.text_area("経歴、特技、研修履歴など", value=str(staff_data.get("詳細メモ", "")), height=250)
        
        submitted = st.form_submit_button("💾 社員情報を保存する", use_container_width=True)
        
        if submitted:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # データの更新
            staff.loc[staff["ID社員"] == staff_id, 
                     ["社員名", "部署", "役職", "電話番号", "Email", "性別", "世代", "フラグ", "編集日時", "最終編集者Email", "詳細メモ"]] = \
                     [new_name, new_dept, new_pos, new_phone, new_email, new_gender, new_gen, new_flag, now, new_last_editor, new_long_memo]
            
            save_staff(staff)
            st.success(f"ID: {staff_id} ({new_name} さん) の社員情報を更新しました！")
            st.balloons()
            st.rerun()

else:
    st.subheader("➕ 社員の詳細新規登録")
    
    with st.form("new_staff_form"):
        try:
            existing_ids = staff["ID社員"].str.replace("STAFF", "").astype(int)
            next_id = f"STAFF{existing_ids.max() + 1:03}"
        except:
            next_id = "STAFF001"
            
        st.write(f"**新規発行ID:** `{next_id}`")
        
        col_new1, col_new2 = st.columns(2)
        with col_new1:
            name = st.text_input("👤 社員名（必須）")
            dept = st.selectbox("🏢 部署", ["営業部", "店舗運営部", "商品企画部", "総務部"])
            pos = st.text_input("🎖️ 役職")
            phone = st.text_input("📞 電話番号")
            email = st.text_input("📧 Email")
        with col_new2:
            gender = st.selectbox("👤 性別", ["男性", "女性", "回答しない"])
            generation = st.selectbox("🎂 世代", ["10代", "20代", "30代", "40代", "50代以上"])
            flag = st.selectbox("🚩 フラグ", ["通常", "重要", "要注意"])
            editor_email = st.text_input("👤 入力者Email", value="admin@example.com")
            
        st.divider()
        st.write("**📜 社員詳細・特記事項（長文メモ）**")
        long_memo = st.text_area("経歴や特技など詳細に記録")
        
        submitted = st.form_submit_button("✨ この内容で社員登録を行う", use_container_width=True)
        
        if submitted:
            if name:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_row = {
                    "ID社員": next_id, "社員名": name, "部署": dept, "役職": pos,
                    "電話番号": phone, "Email": email, "性別": gender, "世代": generation, "フラグ": flag,
                    "作成日時": now, "編集日時": now, 
                    "初期入力者Email": editor_email, "最終編集者Email": editor_email,
                    "詳細メモ": long_memo
                }
                new_df = pd.concat([staff, pd.DataFrame([new_row])], ignore_index=True)
                save_staff(new_df)
                st.session_state.selected_staff_id = next_id
                st.success(f"新しく {name} さんを登録しました！")
                st.balloons()
                st.rerun()
            else:
                st.error("「社員名」は必須項目です。")
