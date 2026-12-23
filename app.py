import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 網站設定
st.set_page_config(
    page_title="低碳混凝土最佳化選型系統",
    page_icon="🌿",
    layout="wide"
)

# 2. 注入自訂 CSS 美化介面
st.markdown("""
<style>
    /* 整體背景微調 */
    .stApp {
        background-color: #f4f7f6;
    }
    /* 頂部漸層標題橫幅 */
    .hero-banner {
        background: linear-gradient(135deg, #0f4c3a 0%, #1b7a5d 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(15, 76, 58, 0.15);
    }
    .hero-banner h1 {
        color: white !important;
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    .hero-banner p {
        color: #d8f3dc;
        margin: 0.5rem 0 0 0;
        font-size: 1.05rem;
    }
    /* KPI 數據卡片樣式 */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        border-left: 5px solid #2ecc71;
    }
    /* 側邊欄背景 */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e6ece9;
    }
    /* 按鈕圓角美化 */
    .stDownloadButton button {
        background-color: #1b7a5d;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1.2rem;
        font-weight: 600;
    }
    .stDownloadButton button:hover {
        background-color: #0f4c3a;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# 3. 頂部標題橫幅
st.markdown("""
<div class="hero-banner">
    <h1>🌿 低碳混凝土最佳化選型系統</h1>
    <p>結合 BIM 算量與 AI 強度預測，在預算與工期限制下自動計算最省碳的配比組合</p>
</div>
""", unsafe_allow_html=True)

# 4. 側邊欄：參數設定
with st.sidebar:
    st.markdown("### ⚙️ 專案參數設定")
    uploaded_file = st.file_uploader("上傳 BIM 模型 (.ifc) 或體積表 (.csv)", type=["ifc", "csv"])
    st.divider()
    budget = st.slider("💰 總預算上限（萬元）", min_value=100, max_value=1000, value=500, step=50)
    demold_days = st.selectbox("⏱️ 要求拆模工期（天）", options=[7, 14, 28], index=0)
    st.divider()
    st.caption("目前使用：模擬測試數據（待串接 optimizer.py）")

if uploaded_file is not None:
    st.toast(f"成功讀取檔案：{uploaded_file.name}", icon="✅")

# 5. 模擬計算結果
baseline_carbon = 1250
optimized_carbon = int(1250 - (budget * 0.6))
saved_carbon = baseline_carbon - optimized_carbon
saved_pct = round((saved_carbon / baseline_carbon) * 100, 1)

# 6. 關鍵指標卡片 (KPI)
col1, col2, col3 = st.columns(3)
col1.metric("傳統配方碳排", f"{baseline_carbon:,} tCO₂e")
col2.metric("AI 最佳化碳排", f"{optimized_carbon:,} tCO₂e", f"-{saved_pct}%")
col3.metric("總預估減碳量", f"{saved_carbon:,} tCO₂e", "環境效益顯著")

st.write("")  # 增加一點間距

# 7. 分頁切換顯示圖表與採購單
tab1, tab2 = st.tabs(["📊 減碳效益對比", "📋 建議採購單與匯出"])

with tab1:
    chart_data = pd.DataFrame({
        "方案": ["傳統混凝土方案", "AI 最佳化低碳方案"],
        "碳排放量 (tCO₂e)": [baseline_carbon, optimized_carbon]
    })
    fig = px.bar(
        chart_data,
        x="方案",
        y="碳排放量 (tCO₂e)",
        color="方案",
        text="碳排放量 (tCO₂e)",
        color_discrete_sequence=["#95a5a6", "#1b7a5d"]
    )
    fig.update_traces(textposition="outside", textfont_size=14, marker_line_width=0)
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="white",
        showlegend=False,
        margin=dict(t=40, b=20, l=20, r=20),
        yaxis=dict(showgrid=True, gridcolor="#ecf0f1"),
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    purchase_order = pd.DataFrame({
        "構件類別": ["柱 (Column)", "梁 (Beam)", "板 (Slab)"],
        "推薦低碳配方": ["LC-Mix 04 (高爐石 30%)", "LC-Mix 07 (飛灰 20%)", "LC-Mix 02 (低鹼低碳)"],
        "需求體積 (m³)": [120, 180, 350],
        "預估單價 (元/m³)": [3200, 3100, 2950]
    })
    purchase_order["預估小計 (元)"] = purchase_order["需求體積 (m³)"] * purchase_order["預估單價 (元/m³)"]
    st.dataframe(purchase_order, use_container_width=True, hide_index=True)

    csv_data = purchase_order.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 下載建議採購單 (CSV)",
        data=csv_data,
        file_name="低碳混凝土採購單.csv",
        mime="text/csv"
    )
