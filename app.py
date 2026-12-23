import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="低碳混凝土最佳化選型系統", layout="wide")
st.title("🏗️ 低碳混凝土最佳化選型系統")
st.write("上傳 BIM 模型體積表，並設定預算限制，系統將自動計算最省碳的混凝土組合。")

st.sidebar.header("參數設定")
uploaded_file = st.sidebar.file_uploader("上傳 BIM 模型 (.ifc) 或體積表 (.csv)", type=["ifc", "csv"])
budget = st.sidebar.slider("設定總預算上限（萬元）", min_value=100, max_value=1000, value=500, step=50)
demold_days = st.sidebar.selectbox("要求拆模工期（天）", options=[7, 14, 28], index=0)

if uploaded_file is not None:
    st.success(f"成功讀取檔案：{uploaded_file.name}")
    if uploaded_file.name.endswith(".csv"):
        df_volume = pd.read_csv(uploaded_file)
        with st.expander("查看上傳的體積表資料"):
            st.dataframe(df_volume)

# 模擬計算結果（之後可串接組員 C 的 optimizer.py）
baseline_carbon = 1250
optimized_carbon = int(1250 - (budget * 0.6))
saved_carbon = baseline_carbon - optimized_carbon
saved_pct = round((saved_carbon / baseline_carbon) * 100, 1)

col1, col2, col3 = st.columns(3)
col1.metric("傳統配方碳排", f"{baseline_carbon} tCO₂e")
col2.metric("最佳化配方碳排", f"{optimized_carbon} tCO₂e", f"-{saved_pct}%")
col3.metric("總預估減碳量", f"{saved_carbon} tCO₂e")

st.divider()

st.subheader("📊 減碳效益對比圖")
chart_data = pd.DataFrame({
    "方案": ["傳統混凝土方案", "AI 最佳化低碳方案"],
    "碳排放量 (tCO₂e)": [baseline_carbon, optimized_carbon]
})
fig = px.bar(chart_data, x="方案", y="碳排放量 (tCO₂e)", color="方案", text="碳排放量 (tCO₂e)", color_discrete_sequence=["#7f8c8d", "#2ecc71"])
st.plotly_chart(fig, use_container_width=True)

st.subheader("📋 建議採購單")
purchase_order = pd.DataFrame({
    "構件": ["柱", "梁", "板"],
    "推薦低碳配方": ["LC-Mix 04 (高爐石30%)", "LC-Mix 07 (飛灰20%)", "LC-Mix 02 (低鹼低碳)"],
    "需求體積 (m³)": [120, 180, 350],
    "預估單價 (元/m³)": [3200, 3100, 2950]
})
st.dataframe(purchase_order, use_container_width=True)

csv_data = purchase_order.to_csv(index=False).encode("utf-8-sig")
st.download_button(label="📥 下載採購單 (CSV)", data=csv_data, file_name="低碳混凝土採購單.csv", mime="text/csv")
