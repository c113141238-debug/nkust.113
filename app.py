import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="低碳混凝土選型系統",
    layout="wide"
)

# 定義簡約 SVG 線條圖示
ICON_CUBE = """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#E04A1A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 10px;"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path><polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline><line x1="12" y1="22.08" x2="12" y2="12"></line></svg>"""

ICON_UPLOAD = """<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#E04A1A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -3px; margin-right: 6px;"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>"""

ICON_CLOCK = """<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#E04A1A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -3px; margin-right: 6px;"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>"""

ICON_SLIDER = """<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#E04A1A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -3px; margin-right: 6px;"><line x1="4" y1="21" x2="4" y2="14"></line><line x1="4" y1="10" x2="4" y2="3"></line><line x1="12" y1="21" x2="12" y2="12"></line><line x1="12" y1="8" x2="12" y2="3"></line><line x1="20" y1="21" x2="20" y2="16"></line><line x1="20" y1="12" x2="20" y2="3"></line><line x1="1" y1="14" x2="7" y2="14"></line><line x1="9" y1="8" x2="15" y2="8"></line><line x1="17" y1="16" x2="23" y2="16"></line></svg>"""

ICON_BAR = """<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#1A1A1A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -3px; margin-right: 6px;"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>"""

ICON_TABLE = """<svg xmlns="http://www.w3.org/2000/svg" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#1A1A1A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: -3px; margin-right: 6px;"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="3" y1="9" x2="21" y2="9"></line><line x1="9" y1="21" x2="9" y2="9"></line></svg>"""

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
        display: flex;
        align-items: center;
        font-size: 2.1rem;
        font-weight: 800;
        color: #1A1A1A;
        margin: 0 0 0.35rem 0;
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
    /* 區塊小標題 */
    .section-label {
        font-size: 0.95rem;
        font-weight: 700;
        color: #1A1A1A;
        margin-bottom: 0.45rem;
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
    .stTabs [data-baseweb="tab
