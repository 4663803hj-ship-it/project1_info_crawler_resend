import os
import streamlit as st
import pandas as pd
from datetime import datetime

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="AI & Tech Policy Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Injected CSS styling (Matching corporate reporting layout)
st.markdown("""
<style>
    /* Reset main background to white */
    .stApp {
        background-color: #ffffff !important;
    }
    
    /* Top Corporate Navy Header */
    .main-header {
        background-color: #0f172a;
        color: #ffffff;
        padding: 30px;
        border-radius: 8px;
        margin-bottom: 25px;
    }
    .main-header h1 {
        margin: 0;
        color: #ffffff !important;
        font-size: 26px;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 8px 0 0 0;
        color: #94a3b8;
        font-size: 14px;
        line-height: 1.5;
    }
    
    /* Green Success Status Banner */
    .success-banner {
        background-color: #dcfce7;
        color: #15803d;
        padding: 12px 18px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 13.5px;
        margin-bottom: 25px;
        border: 1px solid #bbf7d0;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* KPI Card styling (Light Gray) */
    .metric-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }
    .metric-val {
        font-size: 26px;
        font-weight: 700;
        color: #0f172a;
    }
    .metric-lbl {
        font-size: 12.5px;
        color: #64748b;
        margin-top: 4px;
    }
    
    /* Recommended Article Cards (Light Gray) */
    .article-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 18px;
        margin-bottom: 16px;
        transition: transform 0.1s ease;
    }
    .article-card:hover {
        border-color: #cbd5e1;
    }
    .article-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .article-source {
        font-size: 11px;
        font-weight: 700;
        background-color: #e2e8f0;
        color: #0f172a;
        padding: 2px 6px;
        border-radius: 4px;
    }
    .article-score {
        font-size: 11px;
        font-weight: 700;
        background-color: #dcfce7;
        color: #15803d;
        padding: 2px 6px;
        border-radius: 4px;
    }
    .article-title-text {
        font-size: 16px;
        font-weight: 700;
        margin: 0 0 6px 0;
        line-height: 1.4;
    }
    .article-title-text a {
        color: #0f172a !important;
        text-decoration: none;
    }
    .article-title-text a:hover {
        color: #1d4ed8 !important;
        text-decoration: underline;
    }
    .article-date {
        font-size: 11px;
        color: #64748b;
        margin-bottom: 10px;
    }
    .article-summary-text {
        font-size: 13px;
        color: #334155;
        line-height: 1.6;
        margin-bottom: 12px;
    }
    .btn-link-text {
        font-size: 12px;
        font-weight: 700;
        color: #1d4ed8;
        text-decoration: none;
    }
    .btn-link-text:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

# 1. Main Header block (Dark Navy)
st.markdown("""
<div class="main-header">
    <h1>🎯 AI & Tech Policy Daily Dashboard</h1>
    <p>인공지능, 자동화, 클라우드, 데이터, 보안 및 디지털 전환 분야의 핵심 기사 선별 보고서</p>
</div>
""", unsafe_allow_html=True)

# 2. Status Banner (Green SUCCESS)
st.markdown("""
<div class="success-banner">
    ● 데이터 수집 및 기사 정제 분석 정상 완료 (SUCCESS)
</div>
""", unsafe_allow_html=True)

# Path definitions
RAW_PATH = os.path.join("data", "raw", "crawled_policy_news.csv")
CLEANED_PATH = os.path.join("data", "processed", "cleaned_policy_news.csv")
RECOMMENDED_PATH = os.path.join("data", "processed", "recommended_policy_news.csv")

# Load datasets safely
@st.cache_data
def load_data(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()

df_raw = load_data(RAW_PATH)
df_clean = load_data(CLEANED_PATH)
df_rec = load_data(RECOMMENDED_PATH)

# Check data existence
if df_clean.empty or df_rec.empty:
    st.error("⚠️ 데이터 정제 파일 또는 추천 목록 CSV 파일을 찾을 수 없습니다. 파이프라인 스크립트를 먼저 실행해주세요.")
    st.stop()

# 3. Top KPI Metric Grid
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{len(df_raw)}건</div>
        <div class="metric-lbl">수집된 원본 기사</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{len(df_clean)}건</div>
        <div class="metric-lbl">정제 및 중복제거 기사</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{df_rec['recommend_score'].max() if not df_rec.empty else 0}점</div>
        <div class="metric-lbl">금일 기사 최고 추천 점수</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{current_time}</div>
        <div class="metric-lbl">보고서 갱신 시각</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# 4. Search and filters Sidebar
st.sidebar.header("🔍 기사 필터링 및 검색")
search_query = st.sidebar.text_input("제목 및 본문 검색어", "")

category_filter = st.sidebar.selectbox(
    "특정 IT/정책 카테고리 필터",
    ["전체 보기", "AI", "자동화", "클라우드", "데이터", "보안", "디지털 전환"]
)

st.sidebar.markdown("""
---
**💡 대시보드 사용법**
- 상단 카드는 수집부터 정제까지의 통계를 나타냅니다.
- 기사 하단의 **본문 바로가기**를 클릭하시면 원본 상세 기사를 보실 수 있습니다.
""")

# Slicing datasets
df_display_top = df_rec.head(10) # We focus on top 10

# Filter the dataset based on inputs
def filter_articles(df, query, cat):
    filtered = df.copy()
    
    # 1. Search Query
    if query:
        query_lower = query.lower()
        title_match = filtered['title'].astype(str).str.lower().str.contains(query_lower)
        summary_match = filtered['summary'].astype(str).str.lower().str.contains(query_lower)
        content_match = filtered['content'].astype(str).str.lower().str.contains(query_lower)
        filtered = filtered[title_match | summary_match | content_match]
        
    # 2. Category Matching Rules
    if cat != "전체 보기":
        cat_keywords = {
            "AI": ["ai", "인공지능", "생성형", "llm", "chatgpt"],
            "자동화": ["automation", "robot", "자동화", "로봇"],
            "클라우드": ["cloud", "클라우드", "aws", "azure", "saas"],
            "데이터": ["data", "데이터", "빅데이터", "분석"],
            "보안": ["security", "보안", "사이버보안", "해킹", "정보보호"],
            "디지털 전환": ["digital transformation", "dx", "dt", "디지털 전환", "디지털 혁신"]
        }
        keywords = cat_keywords[cat]
        matches = []
        for _, row in filtered.iterrows():
            text = (str(row.get('title', '')) + " " + str(row.get('summary', '')) + " " + str(row.get('content', ''))).lower()
            has_match = any(kw in text for kw in keywords)
            matches.append(has_match)
        filtered = filtered[matches]
        
    return filtered

# Filter top 10 recommendations
df_filtered_top = filter_articles(df_display_top, search_query, category_filter)

# Create layout sections
tab1, tab2, tab3 = st.tabs(["📢 TOP 10 맞춤형 추천 기사", "📁 전체 정제 기사 목록", "⬇️ 데이터 다운로드"])

with tab1:
    st.subheader("오늘의 핵심 추천 뉴스 TOP 10")
    if df_filtered_top.empty:
        st.info("검색 조건에 맞는 추천 기사가 없습니다. 다른 검색어나 필터를 선택해보세요.")
    else:
        for idx, row in df_filtered_top.iterrows():
            title = row.get('title', 'No Title')
            url = row.get('source_url', '#')
            source = row.get('source_name', 'Unknown')
            date = row.get('date', 'Unknown Date')
            summary = row.get('summary', '') or row.get('content', '')[:300] + "..."
            score = row.get('recommend_score', 0)
            
            # Print card via custom CSS
            st.markdown(f"""
            <div class="article-card">
                <div class="article-meta">
                    <span class="article-source">{source}</span>
                    <span class="article-score">★ 추천점수: {score}점</span>
                </div>
                <div class="article-title-text">
                    <a href="{url}" target="_blank">{title}</a>
                </div>
                <div class="article-date">📅 발행일: {date}</div>
                <div class="article-summary-text">{summary}</div>
                <a href="{url}" target="_blank" class="btn-link-text">상세 기사 본문 읽기 &rarr;</a>
            </div>
            """, unsafe_allow_html=True)
            st.write("")

with tab2:
    st.subheader("정제된 기사 전체 리스트")
    df_filtered_all = filter_articles(df_clean, search_query, category_filter)
    
    if df_filtered_all.empty:
        st.info("조건에 일치하는 기사가 없습니다.")
    else:
        # Simple dataframe display for beginners
        display_cols = ["title", "source_name", "date", "source_url"]
        st.dataframe(df_filtered_all[display_cols], use_container_width=True)

with tab3:
    st.subheader("데이터 파일 다운로드")
    st.write("실무 및 다른 분석 도구(Excel 등)에서 활용할 수 있도록 CSV 파일을 내려받을 수 있습니다.")
    
    # Download buttons
    csv_rec = df_rec.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        label="📥 TOP 20 추천 기사 목록 다운로드 (CSV)",
        data=csv_rec,
        file_name="recommended_policy_news.csv",
        mime="text/csv"
    )
    
    csv_clean = df_clean.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        label="📥 정제 완료 전체 기사 목록 다운로드 (CSV)",
        data=csv_clean,
        file_name="cleaned_policy_news.csv",
        mime="text/csv"
    )
