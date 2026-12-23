import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="低碳混凝土選型系統",
    layout="wide"
)

# 注入標準商務藍配色 CSS
st.markdown("""
<style>
    /* 整體乾淨淺灰底 */
    .stApp {
        background-color: #F5F7FA;
        color: #1F2937;
    }
    /* 頂部留白 */
    .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1150px;
    }
    /* 標題區 */
    .minimal-header {
        margin-bottom: 1.8rem;
        border-bottom: 2px solid #E5E7EB;
        padding-bottom: 1rem;
    }
    .minimal-header h1 {
        font-size: 1.85rem;
        font-weight: 700;
        color: #1E3A8A;
        margin: 0;
    }
    .minimal-header p {
        color: #4B5563;
        font-size: 0.95rem;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    /* 數據卡片：純白底＋細灰框 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    div[data-testid="stMetricLabel"] {
        color: #6B7280 !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #111827 !important;
        font-size: 1.9rem !important;
        font-weight: 700 !important;
    }
    /* 側邊欄 */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    /* 下載按鈕：標準商務藍 */
    .stDownloadButton button {
        background-color: #2563EB;
        color: #FFFFFF;
        border-radius: 6px;
        border: none;
        padding: 0.55rem 1.25rem;
        font-size: 0.9rem;
        font-weight: 500;
        transition: all 0.2s;
    }
    .stDownloadButton button:hover {
        background-color: #1D4ED8;
        color: #FFFFFF;
    }
    /* 分頁標籤 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.5rem;
        border-bottom: 1px solid #E5E7EB;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.95rem;
        font-weight: 500;
        color: #6B7280;
        padding-bottom: 0.75rem;
    }
    .stTabs [aria-selected="true"] {
        color: #2563EB !important;
        border-bottom-color: #2563EB !important;
    }
</style>
""", unsafe_allow_html=True)

# 初始化預算狀態，讓滑桿與輸入框可以雙向同步
if "budget" not in st.session_state:
    st.session_state.budget = 500

def update_from_slider():
    st.session_state.budget = st.session_state.budget_slider
    st.session_state.budget_input = st.session_state.budget_slider

def update_from_input():
    st.session_state.budget = st.session_state.budget_input
    # 滑桿範圍限制在 100~1000，若輸入超出此範圍則避免報錯
    st.session_state.budget_slider = min(max(st.session_state.budget_input, 100), 1000)

# 1. 頂部標題
st.markdown("""
<div class="minimal-header">
    <h1>低碳混凝土選型系統</h1>
    <p>BIM 算量與 AI 強度預測 — 在預算與工期限制下找出最佳減碳配比</p>
</div>
""", unsafe_allow_html=True)

# 2. 側邊欄
with st.sidebar:
    st.markdown("#### 參數設定")
    uploaded_file = st.file_uploader("上傳模型 (.ifc) 或體積表 (.csv)", type=["ifc", "csv"])
    st.write("")
    
    # 預算：滑桿 + 自行輸入框
    st.slider(
        "總預算上限（萬元）",
        min_value=100,
        max_value=1000,
        value=min(max(st.session_state.budget, 100), 1000),
        step=50,
        key="budget_slider",
        on_change=update_from_slider
    )
    st.number_input(
        "或自行輸入預算（萬元）",
        min_value=0,
        max_value=5000,
        value=st.session_state.budget,
        step=10,
        key="budget_input",
        on_change=update_from_input
    )
    budget = st.session_state.budget

    st.write("")
    demold_days = st.selectbox("要求拆模工期（天）", options=[7, 14, 28], index=0)
    st.divider()
    st.caption("資料狀態：模擬數據展示中")

if uploaded_file is not None:
    st.toast(f"已載入：{uploaded_file.name}")

# 3. 模擬數據（避免預算輸入過大導致碳排變負數，加上 max(0, ...) 保護）
baseline_carbon = 1250
optimized_carbon = max(0, int(1250 - (budget * 0.6)))
saved_carbon = baseline_carbon - optimized_carbon
saved_pct = round((saved_carbon / baseline_carbon) * 100, 1)

# 4. 關鍵數據卡片
c1, c2, c3 = st.columns(3)
c1.metric("傳統方案碳排", f"{baseline_carbon:,} tCO2e")
c2.metric("最佳化方案碳排", f"{optimized_carbon:,} tCO2e", f"-{saved_pct}%")
c3.metric("預估總減碳量", f"{saved_carbon:,} tCO2e")

st.write("")
st.write("")

# 5. 分頁區塊
tab1, tab2 = st.tabs(["減碳效益對比", "採購明細與匯出"])

with tab1:
    st.write("")
    chart_data = pd.DataFrame({
        "方案": ["傳統混凝土方案", "AI 最佳化低碳方案"],
        "碳排放量 (tCO2e)": [baseline_carbon, optimized_carbon]
    })
    fig = px.bar(
        chart_data,
        x="方案",
        y="碳排放量 (tCO2e)",
        color="方案",
        text="碳排放量 (tCO2e)",
        color_discrete_sequence=["#9CA3AF", "#2563EB"]
    )
    fig.update_traces(
        textposition="outside",
        textfont=dict(size=14, color="#1F2937"),
        marker_line_width=0,
        width=0.45
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="#FFFFFF",
        showlegend=False,
        margin=dict(t=40, b=30, l=20, r=20),
        yaxis=dict(showgrid=True, gridcolor="#F3F4F6", title=""),
        xaxis=dict(title="", tickfont=dict(size=13, color="#374151")),
        height=380
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.write("")
    purchase_order = pd.DataFrame({
        "構件類別": ["柱 (Column)", "梁 (Beam)", "板 (Slab)"],
        "推薦低碳配方": ["LC-Mix 04 (高爐石 30%)", "LC-Mix 07 (飛灰 20%)", "LC-Mix 02 (低鹼低碳)"],
        "需求體積 (m3)": [120, 180, 350],
        "預估單價 (元/m3)": [3200, 3100, 2950]
    })
    purchase_order["預估小計 (元)"] = purchase_order["需求體積 (m3)"] * purchase_order["預估單價 (元/m3)"]
    st.dataframe(purchase_order, use_container_width=True, hide_index=True)

    st.write("")
    csv_data = purchase_order.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="下載建議採購單 (CSV)",
        data=csv_data,
        file_name="低碳混凝土採購單.csv",
        mime="text/csv"
    )
