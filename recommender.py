import os
import sys
import io
import pandas as pd

# Reconfigure output to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Recommendation keywords by category
KEYWORDS_MAP = {
    "AI": ["ai", "artificial intelligence", "generative ai", "llm", "chatgpt", "인공지능", "생성형 ai", "생성형", "챗지피티", "거대언어모델"],
    "자동화": ["automation", "robot", "rpa", "자동화", "로봇"],
    "클라우드": ["cloud", "aws", "azure", "saas", "클라우드"],
    "데이터": ["data", "big data", "analytics", "데이터", "빅데이터", "분석"],
    "보안": ["security", "cybersecurity", "보안", "사이버보안", "해킹", "정보보호"],
    "디지털 전환": ["digital transformation", "dx", "dt", "디지털 전환", "디지털 혁신"]
}

def calculate_article_score(row):
    title = str(row.get('title', '')).lower()
    summary = str(row.get('summary', '')).lower()
    content = str(row.get('content', '')).lower()
    
    score = 0
    for category, phrases in KEYWORDS_MAP.items():
        for phrase in phrases:
            # Calculate occurrences
            title_count = title.count(phrase)
            summary_count = summary.count(phrase)
            content_count = content.count(phrase)
            
            # Weighted scoring: Title (5x), Summary (2x), Content (1x)
            score += (title_count * 5) + (summary_count * 2) + (content_count * 1)
            
    return score

def main():
    print("==================================================")
    print("Starting Recommendation Scoring and Ranking...")
    print("==================================================")
    
    cleaned_path = os.path.join("data", "processed", "cleaned_policy_news.csv")
    if not os.path.exists(cleaned_path):
        print(f"Error: Cleaned dataset not found at {cleaned_path}")
        sys.exit(1)
        
    df = pd.read_csv(cleaned_path)
    print(f"Loaded cleaned dataset with {len(df)} rows.")
    
    if len(df) == 0:
        print("Warning: Cleaned dataset is empty. Cannot recommend.")
        sys.exit(1)
        
    # Calculate scores
    df['recommend_score'] = df.apply(calculate_article_score, axis=1)
    
    # Sort by score in descending order
    df_sorted = df.sort_values(by='recommend_score', ascending=False)
    
    # Select top 20 recommendations
    top_20 = df_sorted.head(20)
    
    # Save recommended articles to recommended_policy_news.csv
    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)
    out_file = os.path.join(processed_dir, "recommended_policy_news.csv")
    
    top_20.to_csv(out_file, index=False, encoding="utf-8-sig")
    print(f"Saved top 20 recommended articles to: {out_file}")
    
    # Evaluation statistics
    print("\n==================================================")
    print("Recommendation Top 5 Results:")
    print("==================================================")
    for idx, (_, row) in enumerate(top_20.head(5).iterrows()):
        print(f"[{idx + 1}] Score: {row['recommend_score']} | Title: {row['title']}")
        print(f"    Source: {row['source_name']} | URL: {row['source_url'][:60]}...")
        print("-" * 50)
        
    print(f"\nCompleted recommendation ranking! Saved {len(top_20)} entries to recommendations.")
    print("==================================================")

if __name__ == "__main__":
    main()
