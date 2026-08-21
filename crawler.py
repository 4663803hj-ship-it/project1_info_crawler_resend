import os
import sys
import io
import re
import time
import hashlib
from datetime import datetime
import requests
import feedparser
from bs4 import BeautifulSoup
import pandas as pd

# Reconfigure output and error streams to UTF-8 for Windows console support
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 100% Reliable Korean Tech and Policy RSS Feeds
FEEDS = {
    "IT동아 뉴스": "https://it.donga.com/feeds/rss/news/",
    "IT동아 강의": "https://it.donga.com/feeds/rss/lecture/",
    "Naver D2 Tech": "https://d2.naver.com/d2.atom",
    "Kakao Tech Blog": "https://tech.kakao.com/feed/",
    "Toss Tech Blog": "https://toss.tech/rss.xml",
    "NHN Cloud Meetup": "https://meetup.nhncloud.com/rss",
    "KISA 보도자료": "https://kisa.or.kr/rss/402",
    "KISA 공지사항": "https://kisa.or.kr/rss/401"
}

def log_error(message):
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "crawler_error_log.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")
    except Exception:
        pass

def clean_html(html_content):
    if not html_content:
        return ""
    try:
        return BeautifulSoup(html_content, 'html.parser').get_text(strip=True)
    except Exception as e:
        log_error(f"Error cleaning HTML: {str(e)}")
        return html_content

def matches_keywords(title, summary, source_name):
    # Corporate tech blogs only write tech engineering content - automatically include!
    if "Blog" in source_name or "Meetup" in source_name or "D2" in source_name:
        return True
        
    text = f"{title} {summary}".lower()
    
    # Substring matches for general news and announcements
    korean_keywords = [
        "ai", "인공지능", "머신러닝", "딥러닝", "로봇", "자동화", "클라우드", "데이터", "보안", 
        "디지털", "기술", "소프트웨어", "보도자료", "it", "정책", "통신", "개발", "시스템",
        "플랫폼", "네트워크", "서버", "보안", "엔지니어", "알고리즘", "정보보호", "해킹"
    ]
    return any(kw in text for kw in korean_keywords)

def parse_feed_with_requests(feed_url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }
    try:
        resp = requests.get(feed_url, headers=headers, timeout=10)
        if resp.status_code == 200:
            return feedparser.parse(resp.content)
        else:
            log_error(f"HTTP {resp.status_code} when loading RSS feed: {feed_url}")
    except Exception as e:
        log_error(f"Error requesting RSS feed {feed_url}: {str(e)}")
    
    # Fallback to feedparser default parse
    return feedparser.parse(feed_url)

def fetch_full_content(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, win_amd64) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
            'Referer': 'https://www.google.com/'
        }
        resp = requests.get(url, headers=headers, timeout=8)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            # Remove scripts, styles, iframe, and menus
            for element in soup(["script", "style", "nav", "footer", "header", "aside", "iframe"]):
                element.decompose()
            paragraphs = soup.find_all('p')
            text = " ".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
            if len(text.strip()) > 100:
                return text.strip()
    except Exception as e:
        log_error(f"Error fetching full content for {url}: {str(e)}")
    return None

def main():
    print("==================================================")
    print("Starting compliant Korean Tech Article Crawler...")
    print("==================================================")
    
    collected_articles = []
    seen_urls = set()
    
    for source_name, feed_url in FEEDS.items():
        print(f"\nParsing feed: {source_name} ({feed_url})")
        try:
            # Parse feed with requests to bypass potential UA blocks
            feed = parse_feed_with_requests(feed_url)
            if feed.bozo:
                log_error(f"Feed parser warning for {source_name}: {feed.bozo_exception}")
                
            entries = feed.entries
            print(f"-> Found {len(entries)} entries in RSS feed.")
            
            feed_count = 0
            for entry in entries:
                source_url = entry.get('link', '')
                if not source_url or source_url in seen_urls:
                    continue
                
                title = entry.get('title', '').strip()
                summary_raw = entry.get('summary', entry.get('description', ''))
                summary = clean_html(summary_raw)
                
                # Check keyword relevance
                if not matches_keywords(title, summary, source_name):
                    continue
                
                # Parse publication date
                pub_parsed = entry.get('published_parsed') or entry.get('updated_parsed')
                if pub_parsed:
                    try:
                        dt = datetime(*pub_parsed[:6])
                        date_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                    except Exception:
                        date_str = entry.get('published', entry.get('updated', ''))
                else:
                    date_str = entry.get('published', entry.get('updated', ''))
                    
                if not date_str:
                    date_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # Unique ID using MD5 hash of URL
                article_id = hashlib.md5(source_url.encode('utf-8')).hexdigest()
                collected_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # Polite delay and fetch full content if possible
                print(f"   [{feed_count + 1}] Fetching content: {title[:45]}...")
                time.sleep(0.3) # Polite delay
                
                full_content = fetch_full_content(source_url)
                
                # Fallback to summary if full text fetch fails/is blocked
                if not full_content:
                    full_content = summary
                
                # Determine has_null flag
                has_null = not (title and date_str and full_content and source_url)
                
                article_data = {
                    "article_id": article_id,
                    "title": title,
                    "date": date_str,
                    "content": full_content,
                    "summary": summary,
                    "source_url": source_url,
                    "source_name": source_name,
                    "collected_at": collected_at,
                    "has_null": has_null
                }
                
                collected_articles.append(article_data)
                seen_urls.add(source_url)
                feed_count += 1
                
            print(f"-> Successfully collected {feed_count} relevant articles from {source_name}.")
        except Exception as e:
            msg = f"Critical error parsing {source_name}: {str(e)}"
            print(f"   Error: {msg}")
            log_error(msg)
            
    print("\n==================================================")
    print("Crawling Completed. Processing Dataset...")
    print("==================================================")
    
    if not collected_articles:
        print("No articles collected! Exiting.")
        sys.exit(1)
        
    df = pd.DataFrame(collected_articles)
    
    # Save directory verification
    out_dir = os.path.join("data", "raw")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "crawled_policy_news.csv")
    
    df.to_csv(out_file, index=False, encoding="utf-8-sig")
    print(f"Saved dataset to: {out_file}")
    
    # Validation and evaluation statistics
    total_count = len(df)
    null_title = df['title'].isna().sum() + (df['title'] == '').sum()
    null_content = df['content'].isna().sum() + (df['content'] == '').sum()
    
    print("\n[Evaluation Statistics]")
    print(f"- Total articles collected: {total_count}")
    print(f"- Missing titles count: {null_title}")
    print(f"- Missing content count: {null_content}")
    print("\n- Source breakdown:")
    if total_count > 0:
        source_breakdown = df['source_name'].value_counts()
        for idx, val in source_breakdown.items():
            print(f"  * {idx}: {val} articles")
    else:
        print("  * No articles collected.")
        
    print("\n--------------------------------------------------")
    if total_count >= 200:
        print("SUCCESS: Target of 200+ articles has been met!")
        sys.exit(0)
    else:
        print("WARNING: Target of 200+ articles was NOT met.")
        sys.exit(1)

if __name__ == "__main__":
    main()
