import os
import sys
import io
from datetime import datetime
import pandas as pd

# Reconfigure output to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def log_error(message):
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "crawler_error_log.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [Builder] {message}\n")

# Email HTML Template
HTML_TEMPLATE_START = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI & Tech Policy Daily Report</title>
    <style>
        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
            background-color: #ffffff;
            color: #1e293b;
            margin: 0;
            padding: 0;
            -webkit-font-smoothing: antialiased;
        }
        .container {
            max-width: 750px;
            margin: 20px auto;
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            overflow: hidden;
        }
        .header {
            background-color: #0f172a; /* Deep Navy Header */
            color: #ffffff;
            padding: 35px 24px;
            text-align: left;
        }
        .header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        .header p {
            margin: 8px 0 0 0;
            font-size: 14px;
            color: #94a3b8;
            line-height: 1.5;
        }
        .status-bar {
            background-color: #f8fafc;
            padding: 12px 24px;
            border-bottom: 1px solid #e2e8f0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .status-text {
            font-size: 13px;
            color: #64748b;
        }
        .status-badge {
            background-color: #dcfce7; /* Green Success Badge */
            color: #15803d;
            padding: 4px 10px;
            border-radius: 4px;
            font-weight: 700;
            font-size: 12px;
            display: inline-block;
        }
        .content {
            padding: 24px;
        }
        .intro {
            font-size: 14px;
            line-height: 1.6;
            color: #334155;
            margin-bottom: 24px;
            padding-bottom: 16px;
            border-bottom: 1px solid #e2e8f0;
        }
        .article-card {
            background-color: #f8fafc; /* Light Gray Card */
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 20px;
            margin-bottom: 16px;
        }
        .card-meta {
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
        }
        .source-tag {
            font-size: 11px;
            font-weight: 700;
            color: #0f172a;
            background-color: #e2e8f0;
            padding: 2px 6px;
            border-radius: 4px;
        }
        .score-badge {
            font-size: 11px;
            font-weight: 700;
            color: #15803d;
            background-color: #dcfce7;
            padding: 2px 6px;
            border-radius: 4px;
        }
        .article-title {
            margin: 0 0 6px 0;
            font-size: 16px;
            font-weight: 700;
            line-height: 1.4;
        }
        .article-title a {
            color: #0f172a;
            text-decoration: none;
        }
        .article-title a:hover {
            color: #1d4ed8;
            text-decoration: underline;
        }
        .pub-date {
            font-size: 11px;
            color: #64748b;
            margin-bottom: 12px;
        }
        .summary {
            font-size: 13px;
            line-height: 1.6;
            color: #334155;
            margin-bottom: 12px;
        }
        .btn-link {
            font-size: 12px;
            font-weight: 700;
            color: #1d4ed8;
            text-decoration: none;
            display: inline-block;
        }
        .btn-link:hover {
            text-decoration: underline;
        }
        .footer {
            background-color: #f8fafc;
            padding: 24px;
            text-align: center;
            font-size: 11px;
            color: #64748b;
            border-top: 1px solid #e2e8f0;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>🎯 AI & Tech Policy Daily Report</h1>
            <p>인공지능, 자동화, 클라우드, 데이터, 보안 및 디지털 전환 최신 동향 맞춤형 실무 보고서</p>
        </div>
        
        <!-- Status Bar -->
        <div class="status-bar">
            <div class="status-text">
                <strong>생성 일시:</strong> {generated_date}
            </div>
            <div>
                <span class="status-badge">● 데이터 수집 및 분석 성공 (SUCCESS)</span>
            </div>
        </div>
        
        <!-- Content -->
        <div class="content">
            <div class="intro">
                안녕하세요! 오늘의 맞춤형 핵심 뉴스 추천 리스트입니다.<br>
                크롤러가 정책 사이트 및 기술 블로그로부터 수집한 기사 중에서 추천 지수가 가장 높은 **TOP 10** 기사를 선별하였습니다.
            </div>
"""

HTML_TEMPLATE_END = """
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p>본 메일은 크롤러 및 데이터 추천 파이프라인에서 자동으로 빌드된 교육 및 실무 실습용 리포트입니다.</p>
            <p><strong>Antigravity Info Crawler Resend Project</strong> • © 2026. All rights reserved.</p>
        </div>
    </div>
</body>
</html>
"""

def build_html_card(row, idx):
    title = row.get('title', 'No Title')
    source_url = row.get('source_url', '#')
    source_name = row.get('source_name', 'Unknown Source')
    date_str = row.get('date', 'Unknown Date')
    summary = row.get('summary', '') or row.get('content', '')[:300] + "..."
    score = row.get('recommend_score', 0)
    
    if len(summary) > 350:
        summary = summary[:350] + "..."
        
    card = f"""
            <!-- Article Card {idx} -->
            <div class="article-card">
                <div class="card-meta">
                    <span class="source-tag">{source_name}</span>
                    <span class="score-badge">★ 추천 점수: {score}점</span>
                </div>
                <h2 class="article-title">
                    <a href="{source_url}" target="_blank">{title}</a>
                </h2>
                <div class="pub-date">📅 발행일: {date_str}</div>
                <div class="summary">{summary}</div>
                <a href="{source_url}" target="_blank" class="btn-link">기사 본문 바로가기 &rarr;</a>
            </div>
    """
    return card

def main():
    print("==================================================")
    print("Starting Email Report Preview Builder (TOP 10 Optimized)...")
    print("==================================================")
    
    rec_path = os.path.join("data", "processed", "recommended_policy_news.csv")
    if not os.path.exists(rec_path):
        print(f"Error: Recommended dataset not found at {rec_path}")
        sys.exit(1)
        
    df = pd.read_csv(rec_path)
    print(f"Loaded {len(df)} recommended articles.")
    
    if len(df) == 0:
        print("Error: No recommended articles available to build a preview.")
        sys.exit(1)
        
    # Get only top 10 articles for the email as requested
    df_top_10 = df.head(10)
    print(f"Slicing and optimizing top {len(df_top_10)} articles for email card list.")
    
    generated_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Build HTML Preview
    html_content = HTML_TEMPLATE_START.replace("{generated_date}", generated_date)
    for idx, (_, row) in enumerate(df_top_10.iterrows()):
        html_content += build_html_card(row, idx + 1)
    html_content += HTML_TEMPLATE_END
    
    # Write to reports/email_preview.html
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)
    html_file = os.path.join(reports_dir, "email_preview.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"-> Successfully generated HTML preview (TOP 10): {html_file}")
    
    # 2. Build Text Preview
    txt_content = []
    txt_content.append("=" * 70)
    txt_content.append("🎯 AI & Tech Policy Daily Report (Corporate Style)")
    txt_content.append(f"Generated Date: {generated_date}")
    txt_content.append("=" * 70)
    txt_content.append("\n안녕하세요! 크롤러가 엄선한 오늘의 실무 정책/기술 뉴스 TOP 10 추천 리스트입니다.\n")
    
    for idx, (_, row) in enumerate(df_top_10.iterrows()):
        title = row.get('title', 'No Title')
        source_url = row.get('source_url', '#')
        source_name = row.get('source_name', 'Unknown Source')
        date_str = row.get('date', 'Unknown Date')
        summary = row.get('summary', '') or row.get('content', '')[:150] + "..."
        score = row.get('recommend_score', 0)
        
        if len(summary) > 250:
            summary = summary[:250].strip() + "..."
            
        txt_content.append("-" * 70)
        txt_content.append(f"[{idx + 1}] 추천 점수: {score}점 | {title}")
        txt_content.append(f"Source: {source_name} | Published: {date_str}")
        txt_content.append(f"Link: {source_url}")
        txt_content.append(f"\n요약:\n{summary}")
        txt_content.append("-" * 70)
        txt_content.append("")
        
    txt_content.append("\n" + "=" * 70)
    txt_content.append("Antigravity Info Crawler Resend Project • © 2026")
    txt_content.append("=" * 70)
    
    # Write to reports/email_preview.txt
    txt_file = os.path.join(reports_dir, "email_preview.txt")
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write("\n".join(txt_content))
    print(f"-> Successfully generated Text preview: {txt_file}")
    
    print("\n==================================================")
    print("Email Preview Generation Finished Successfully!")
    print("==================================================")

if __name__ == "__main__":
    main()
