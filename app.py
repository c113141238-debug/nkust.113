import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="低碳混凝土選型系統",
    layout="wide"
)

# 注入「暖米白方格紙 + 橘紅/炭黑」工具箱風格 CSS
st.markdown("""
<style>
    /* 1. 整體暖米白方格紙背景 */
    .stApp {
        background-color: #F7F3EB;
        background-image:
            linear-gradient(to right, rgba(0, 0, 0, 0.045) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(0, 0, 0, 0.045) 1px, transparent 1px);
        background-size: 28px 28px;
        color: #1F1F1F;
    }
    /* 隱藏左側邊欄，改為置中單欄排版 */
    section[data-testid="stSidebar"] {
        display: none;
    }
    /* 內容置中並限制最大寬度 */
    .block-container {
        max-width: 920px !important;
        padding-top: 2.5rem !important;
        padding-bottom: 4rem !important;
        margin: 0 auto;
    }
    /* 頂部麵包屑小字 */
    .breadcrumb {
        font-size: 0.85rem;
        color: #6B655D;
        margin-bottom: 0.5rem;
    }
    .breadcrumb span {
        color: #E04A1A;
        font-weight: 500;
    }
    /* 主標題 */
    .page-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #1A1A1A;
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.02em;
    }
    .page-subtitle {
        font-size: 0.95rem;
        color: #5C564F;
        margin-bottom: 1rem;
    }
    /* 左側橘紅線條的說明卡片 */
    .desc-box {
        background-color: #EFEAE0;
        border-left: 3px solid #E04A1A;
        padding: 0.9rem 1.2rem;
        font-size: 0.92rem;
        color: #33302C;
        line-height: 1.6;
        margin-bottom: 1.2rem;
    }
    /* 粗黑分隔線 */
    .thick-divider {
        border-top: 2px solid #1A1A1A;
        margin: 1.5rem 0 1.8rem 0;
    }
    /* 數據卡片：純白底＋俐落黑框 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #1A1A1A;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        box-shadow: 2px 2px 0px #1A1A1A;
    }
    div[data-testid="stMetricLabel"] {
        color: #5C564F !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #1A1A1A !important;
        font-size: 1.75rem !important;
        font-weight: 800 !important;
    }
    /* 下載按鈕：亮橘紅色 */
    .stDownloadButton button {
        background-color: #E04A1A;
        color: #FFFFFF;
        border-radius: 6px;
        border: 1px solid #1A1A1A;
        padding: 0.55rem 1.3rem;
        font-size: 0.9rem;
        font-weight: 600;
        box-shadow: 2px 2px 0px #1A1A1A;
    }
    .stDownloadButton button:hover {
        background-color: #C43D12;
        color: #FFFFFF;
    }
    /* 分頁標籤樣式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.5rem;
        border-bottom: 1px solid #D1CBC0;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.95rem;
        font-weight: 600;
        color: #5C564F;
    }
    .stTabs [aria-selected="true"] {
        color: #E04A1A !important;
        border-bottom-color: #E04A1A !important;
    }
    /* 輸入框外框加深 */
    div[data-baseweb="input"], div[data-baseweb="select"] > div {
        border: 1px solid #1A1A1A !important;
        border-radius: 4px !important;
        background-color: #FFFFFF !important;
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
    st.session_state.budget_slider = min(max(st.session_state.budget_input, 100), 1000)

# 1. 頂部標題與說明區
st.markdown("""
<div class="breadcrumb"><span>首頁</span>  /  低碳混凝土選型系統</div>
<div class="page-title">低碳混凝土選型系統</div>
<div class="page-subtitle">結合 BIM 算量與 AI 強度預測，在預算與工期限制下自動計算最佳減碳配比</div>
<div class="desc-box">
    本工具支援上傳 BIM 模型 (.ifc) 或構件體積表 (.csv)。使用者設定總預算上限與要求拆模工期後，系統將比較傳統混凝土方案與低碳最佳化方案之總碳排放量，並產出建議採購明細。
</div>
<div style="font-size: 0.8rem; color: #7A746B; margin-bottom: 0.6rem;">最後更新   2026-12-23  |  目前狀態：模擬數據展示中</div>
<div class="thick-divider"></div>
""", unsafe_allow_html=True)

# 2. 中央參數輸入區（左右兩欄並排，取代側邊欄）
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown("**步驟一：上傳檔案**")
    uploaded_file = st.file_uploader("上傳 BIM 模型 (.ifc) 或體積表 (.csv)", type=["ifc", "csv"])
    st.write("")
    st.markdown("**要求拆模工期（天）**")
    demold_days = st.selectbox("選擇最短拆模天數", options=[7, 14, 28], index=0, label_visibility="collapsed")

with col_right:
    st.markdown("**步驟二：設定總預算上限（萬元）**")
    st.slider(
        "拖曳調整預算",
        min_value=100,
        max_value=1000,
        value=min(max(st.session_state.budget, 100), 1000),
        step=50,
        key="budget_slider",
        on_change=update_from_slider,
        label_visibility="collapsed"
    )
    st.number_input(
        "或直接輸入預算金額（萬元）",
        min_value=0,
        max_value=5000,
        value=st.session_state.budget,
        step=10,
        key="budget_input",
        on_change=update_from_input
    )

budget = st.session_state.budget

if uploaded_file is not None:
    st.toast(f"已載入檔案：{uploaded_file.name}")

st.markdown('<div style="margin: 1.5rem 0;"></div>', unsafe_allow_html=True)

# 3. 模擬計算結果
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
tab1, tab2 = st.tabs(["減碳效益對比", "建議採購單與匯出"])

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
        color_discrete_sequence=["#9E988E", "#E04A1A"]
    )
    fig.update_traces(
        textposition="outside",
        textfont=dict(size=14, color="#1A1A1A"),
        marker_line_color="#1A1A1A",
        marker_line_width=1.2,
        width=0.45
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="#FFFFFF",
        showlegend=False,
        margin=dict(t=40, b=30, l=20, r=20),
        yaxis=dict(showgrid=True, gridcolor="#EFEAE0", title=""),
        xaxis=dict(title="", tickfont=dict(size=13, color="#1A1A1A")),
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
