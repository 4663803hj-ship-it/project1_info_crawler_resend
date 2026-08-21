import os
import sys
import io
import re
import pandas as pd
from bs4 import BeautifulSoup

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
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] [Cleaner] {message}\n")

def clean_html(text):
    if not isinstance(text, str) or not text:
        return ""
    try:
        # Strip remaining HTML tags
        soup = BeautifulSoup(text, 'html.parser')
        return soup.get_text(strip=True)
    except Exception as e:
        log_error(f"Error cleaning HTML: {str(e)}")
        return text

def remove_ad_phrases(text):
    if not isinstance(text, str) or not text:
        return ""
    # Standard advertising and promotional sentences/words to clean
    ad_patterns = [
        r"(?i)all rights reserved",
        r"(?i)unauthorized reproduction",
        r"(?i)copyright \([c|C]\)",
        r"(?i)무단전재 및 재배포 금지",
        r"(?i)저작권자",
        r"(?i)구독하기",
        r"(?i)subscribe to",
        r"(?i)newsletter",
        r"(?i)promotional code",
        r"(?i)coupon code"
    ]
    cleaned = text
    for pattern in ad_patterns:
        cleaned = re.sub(pattern, "", cleaned)
    return cleaned.strip()

def is_promotional_spam(title, content):
    # Detect promotional/coupon spam articles (like Wired promo codes)
    spam_keywords = [
        "promo code", "coupon code", "coupon", "promo", "discount", "off", 
        "deals", "쿠폰", "할인", "특가", "이벤트", "체험단", "광고"
    ]
    title_lower = str(title).lower()
    content_lower = str(content).lower()
    
    # Check title for spam words
    for kw in spam_keywords:
        if kw in title_lower:
            return True
            
    # Check if content has too many coupon indicators
    coupon_indicators = ["code", "save", "expire", "deal", "discount"]
    indicator_count = sum(1 for ind in coupon_indicators if ind in content_lower)
    if indicator_count >= 4 and len(content_lower) < 1000:
        return True
        
    return False

def clean_title_for_dedup(title):
    # Normalize title by removing non-alphanumeric characters and lowercase
    if not isinstance(title, str):
        return ""
    return re.sub(r'[^a-zA-Z0-9가-힣]', '', title).lower().strip()

def main():
    print("==================================================")
    print("Starting Tech Article Data Cleaner...")
    print("==================================================")
    
    raw_path = os.path.join("data", "raw", "crawled_policy_news.csv")
    if not os.path.exists(raw_path):
        print(f"Error: Raw dataset not found at {raw_path}")
        sys.exit(1)
        
    df = pd.read_csv(raw_path)
    print(f"Loaded raw dataset with {len(df)} rows.")
    
    initial_count = len(df)
    
    # 1. Remove rows with empty/null title or content
    df = df.dropna(subset=['title', 'content'])
    df = df[(df['title'].str.strip() != '') & (df['content'].str.strip() != '')]
    null_removed_count = initial_count - len(df)
    print(f"-> Removed {null_removed_count} rows with null/empty titles or content.")
    
    # 2. Filter out promotional and coupon spam articles
    pre_spam_count = len(df)
    df['is_spam'] = df.apply(lambda row: is_promotional_spam(row['title'], row['content']), axis=1)
    df = df[~df['is_spam']]
    df = df.drop(columns=['is_spam'])
    spam_removed_count = pre_spam_count - len(df)
    print(f"-> Filtered out {spam_removed_count} promotional/coupon spam articles.")
    
    # 3. Clean HTML and strip remaining tags
    df['title'] = df['title'].apply(clean_html)
    df['summary'] = df['summary'].apply(clean_html)
    df['content'] = df['content'].apply(clean_html)
    
    # 4. Strip advertising phrases from body
    df['content'] = df['content'].apply(remove_ad_phrases)
    df['summary'] = df['summary'].apply(remove_ad_phrases)
    
    # 5. Remove too short content (under 150 characters)
    pre_short_count = len(df)
    df = df[df['content'].str.len() >= 150]
    short_removed_count = pre_short_count - len(df)
    print(f"-> Removed {short_removed_count} articles with short content (< 150 chars).")
    
    # 6. Deduplicate by standardized titles and URLs
    pre_dedup_count = len(df)
    df['dedup_title'] = df['title'].apply(clean_title_for_dedup)
    
    # Deduplicate by title key and also source URL
    df = df.drop_duplicates(subset=['dedup_title'])
    df = df.drop_duplicates(subset=['source_url'])
    df = df.drop(columns=['dedup_title'])
    dedup_removed_count = pre_dedup_count - len(df)
    print(f"-> Removed {dedup_removed_count} duplicate or highly similar articles.")
    
    # 7. Recalculate has_null flag
    df['has_null'] = df.apply(lambda row: not (row['title'] and row['date'] and row['content'] and row['source_url']), axis=1)
    
    # Save the processed dataset
    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)
    out_file = os.path.join(processed_dir, "cleaned_policy_news.csv")
    df.to_csv(out_file, index=False, encoding="utf-8-sig")
    
    print("\n==================================================")
    print("Cleaning Completed. Summary:")
    print("==================================================")
    print(f"- Raw Count: {initial_count}")
    print(f"- Null/Empty Removed: {null_removed_count}")
    print(f"- Promotional Spam Removed: {spam_removed_count}")
    print(f"- Short Content Removed: {short_removed_count}")
    print(f"- Duplicates Removed: {dedup_removed_count}")
    print(f"- Cleaned Dataset Saved: {out_file} ({len(df)} rows)")
    print("==================================================")
    
if __name__ == "__main__":
    main()
