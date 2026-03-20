
import pandas as pd
import streamlit as st
import os

def load_data():
    """CSVファイルを読み込み、DataFrameを返す。UTF-8-SIG (BOM付き) を想定。"""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data")
    
    # 読み込み時、念の為BOMを削除して読み込む
    def read_csv_safe(filename):
        path = os.path.join(data_path, filename)
        return pd.read_csv(path, encoding="utf-8-sig")

    customers = read_csv_safe("顧客.csv")
    products = read_csv_safe("商品.csv")
    orders = read_csv_safe("注文.csv")
    staff = read_csv_safe("社員.csv")
    
    try:
        order_details = read_csv_safe("注文詳細.csv")
    except:
        order_details = pd.DataFrame()
        
    return customers, products, orders, order_details, staff

def save_customers(df):
    """顧客データをCSVに保存する"""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "顧客.csv")
    df.to_csv(data_path, index=False, encoding="utf-8-sig")

def save_staff(df):
    """社員データをCSVに保存する"""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "社員.csv")
    df.to_csv(data_path, index=False, encoding="utf-8-sig")

def save_products(df):
    """商品データをCSVに保存する"""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "商品.csv")
    df.to_csv(data_path, index=False, encoding="utf-8-sig")

def save_orders(orders_df, details_df):
    """注文と注文詳細をそれぞれCSVに保存する"""
    data_path = os.path.join(os.path.dirname(__file__), "..", "data")
    orders_df.to_csv(os.path.join(data_path, "注文.csv"), index=False, encoding="utf-8-sig")
    details_df.to_csv(os.path.join(data_path, "注文詳細.csv"), index=False, encoding="utf-8-sig")

def get_merged_orders():
    """注文、顧客、商品のデータを紐付けたDataFrameを返す。カラム名を厳密に指定。"""
    customers, products, orders, order_details, staff = load_data()
    
    # カラム名のマッピング（空白除去などは行わず、CSVの状態に合わせる）
    # 顧客マージ: ID顧客
    merged = pd.merge(orders, customers, on="ID顧客", suffixes=("", "_cust"))
    
    # 注文詳細マージ: ID注文 (orders) == IDT注文 (details)
    if not order_details.empty:
        merged = pd.merge(merged, order_details, left_on="ID注文", right_on="IDT注文", suffixes=("", "_details"))
        # 商品マージ: IDT商品
        merged = pd.merge(merged, products, on="IDT商品", suffixes=("", "_prod"))
        
        # 売上計算
        # 注文詳細の '小計' がある場合はそれを使う。ない場合は 単価 * 個数
        if "小計" in merged.columns:
            merged["売上"] = merged["小計"]
        elif "単価_details" in merged.columns and "個数" in merged.columns:
            merged["売上"] = merged["単価_details"] * merged["個数"]
    else:
        # 注文詳細がない場合、注文.csvの ' 合計金額' (スペース付き) を使う
        # カラム名のリストから、'合計金額' を含むものを探す
        revenue_col = [c for c in orders.columns if "合計金額" in c]
        if revenue_col:
            merged["売上"] = merged[revenue_col[0]]
            
    return merged
