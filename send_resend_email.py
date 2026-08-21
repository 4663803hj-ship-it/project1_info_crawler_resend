import os
import sys
import io
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

# Reconfigure output to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def log_error_file(message):
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "resend_error_log.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [Resend Error] {message}\n")
    except Exception:
        pass

def check_duplicate_send(receiver_email, subject):
    log_file = os.path.join("reports", "resend_send_log.csv")
    if not os.path.exists(log_file):
        return False
        
    try:
        df = pd.read_csv(log_file)
        if df.empty:
            return False
            
        today_str = datetime.now().strftime("%Y-%m-%d")
        
        # Filter for rows matching today's date, receiver, and subject
        # Note: we check if sent_at starts with today's date (YYYY-MM-DD)
        for _, row in df.iterrows():
            sent_at = str(row.get('sent_at', ''))
            row_receiver = str(row.get('receiver_email', '')).strip().lower()
            row_subject = str(row.get('subject', '')).strip()
            row_status = str(row.get('status', '')).upper()
            
            if sent_at.startswith(today_str) and row_receiver == receiver_email.strip().lower() and row_subject == subject.strip() and row_status == "SUCCESS":
                return True
    except Exception as e:
        log_error_file(f"Error checking duplicates in log: {str(e)}")
        
    return False

def append_send_log(receiver, subject, resend_id, status):
    log_dir = "reports"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "resend_send_log.csv")
    
    log_row = {
        "sent_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "receiver_email": receiver,
        "subject": subject,
        "status": status,
        "resend_email_id": resend_id
    }
    df = pd.DataFrame([log_row])
    
    if not os.path.exists(log_file):
        df.to_csv(log_file, index=False, encoding="utf-8-sig")
    else:
        df.to_csv(log_file, mode='a', header=False, index=False, encoding="utf-8-sig")

def print_403_guide():
    print("\n" + "="*50)
    print("❌ 403 Forbidden 오류 해결 안내 (발신 도메인 검증 문제)")
    print("="*50)
    print("Resend API가 403 오류를 반환했습니다. 원인 및 해결 방법은 다음과 같습니다:")
    print("\n1. [발신 이메일 확인]")
    print("   - Resend 무료 계정에서는 오직 기본 발신 주소인 'onboarding@resend.dev'만 사용할 수 있습니다.")
    print("   - 만약 본인의 도메인을 발신자로 사용 중이라면, Resend 대시보드(Domains)에서 DNS 설정이 올바르게 완료되었는지 확인해 주세요.")
    print("\n2. [수신 이메일 제한]")
    print("   - 무료 계정일 경우, 수신자는 오직 Resend 가입에 사용된 '본인 이메일 주소'여야 합니다.")
    print("   - 다른 사람에게 전송하려면 Resend 대시보드의 'Audience' -> 'Single Recipients' 에서 수신자 인증을 완료하거나 유료 플랜으로 변경해야 합니다.")
    print("\n3. [API Key 검증]")
    print("   - 입력된 API Key가 대시보드에서 삭제되었거나 권한이 맞는지 확인해 주세요.")
    print("="*50 + "\n")

def main():
    print("==================================================")
    print("Starting Resend Email Dispatcher with Safeguards...")
    print("==================================================")
    
    # 1. Load environment variables
    load_dotenv()
    
    api_key = os.getenv("RESEND_API_KEY")
    sender_email = os.getenv("SENDER_EMAIL")
    receiver_email = os.getenv("RECEIVER_EMAIL")
    enable_real_send_str = os.getenv("ENABLE_REAL_EMAIL_SEND", "false").strip().lower()
    enable_real_send = (enable_real_send_str == "true")
    
    subject = "🎯 AI & Tech Policy Daily Report"
    
    # HTML preview path check
    html_preview_path = os.path.join("reports", "email_preview.html")
    if not os.path.exists(html_preview_path):
        print(f"Error: Email preview HTML not found at: {html_preview_path}")
        print("Please run email_report_builder.py first to generate the preview.")
        sys.exit(1)
        
    # Read HTML preview
    with open(html_preview_path, "r", encoding="utf-8") as f:
        html_content = f.read()
        
    # 2. Evaluate if we should run in Preview Mode
    if not api_key or api_key == "re_your_api_key_here" or not enable_real_send:
        print("\n[Preview / Simulation Mode Notice]")
        print("ENABLE_REAL_EMAIL_SEND가 false이거나 RESEND_API_KEY가 존재하지 않아 실제 메일을 발송하지 않고 시뮬레이션(Preview Mode)으로 실행합니다.")
        print("-" * 50)
        print(f"- Planned Sender: {sender_email or 'onboarding@resend.dev'}")
        print(f"- Planned Receiver: {receiver_email or 'your_email@example.com'}")
        print(f"- Subject: {subject}")
        print("-" * 50)
        sys.exit(0)
        
    # 3. Duplicate Send Verification Check
    if check_duplicate_send(receiver_email, subject):
        print(f"\n⚠️ 중복 발송 방지 가동!")
        print(f"-> 오늘 날짜({datetime.now().strftime('%Y-%m-%d')})에 동일한 수신자({receiver_email})와 제목('{subject}')으로 발송된 기록이 존재합니다.")
        print("-> 실제 이메일 발송을 취소하고 프로그램을 안전하게 종료합니다.")
        print("==================================================")
        sys.exit(0)
        
    # 4. Proceed with actual email dispatch
    print("\nConnecting to Resend API for actual dispatch...")
    try:
        import resend
        resend.api_key = api_key
        
        # Dispatch params
        params = {
            "from": sender_email,
            "to": [receiver_email],
            "subject": subject,
            "html": html_content
        }
        
        response = resend.Emails.send(params)
        
        # Extract dispatch ID
        resend_id = "Unknown"
        if hasattr(response, "id"):
            resend_id = response.id
        elif isinstance(response, dict) and "id" in response:
            resend_id = response["id"]
        elif hasattr(response, "get"):
            resend_id = response.get("id", "Unknown")
            
        print(f"SUCCESS: Email successfully dispatched via Resend API!")
        print(f"- Resend Response ID: {resend_id}")
        
        # Append successful record to transaction logs
        append_send_log(receiver_email, subject, resend_id, "SUCCESS")
        print("Saved transaction record to reports/resend_send_log.csv")
        print("==================================================")
        
    except Exception as e:
        err_msg = str(e)
        log_error_file(err_msg)
        append_send_log(receiver_email, subject, "FAILED", f"ERROR: {err_msg[:50]}")
        
        # Print custom guide for 403 Forbidden errors
        if "403" in err_msg or "Forbidden" in err_msg or "forbidden" in err_msg:
            print_403_guide()
        else:
            print(f"ERROR: Failed to dispatch email. Error logged to logs/resend_error_log.txt")
            print(f"Error Details: {err_msg}")
            print("==================================================")
        sys.exit(1)

if __name__ == "__main__":
    main()
