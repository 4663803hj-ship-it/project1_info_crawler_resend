import os
import sys
import io
import re
from dotenv import load_dotenv

# Reconfigure output to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def validate_email(email):
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(pattern, email))

def main():
    print("==================================================")
    print("Resend .env 환경 변수 검증 및 사전 체크 시스템")
    print("==================================================")
    
    # Load .env
    load_dotenv()
    
    api_key = os.getenv("RESEND_API_KEY")
    sender_email = os.getenv("SENDER_EMAIL")
    receiver_email = os.getenv("RECEIVER_EMAIL")
    enable_real_send_str = os.getenv("ENABLE_REAL_EMAIL_SEND", "false").strip().lower()
    
    errors = []
    
    # 1. Check if values are still default placeholders
    if not api_key or api_key == "re_your_api_key_here":
        errors.append("- [RESEND_API_KEY 오류]: API Key 값을 실제 발급받은 키로 변경해주세요. (현재 기본 예시값 상태)")
    elif not api_key.startswith("re_"):
        errors.append(f"- [RESEND_API_KEY 오류]: Resend API 키는 반드시 're_'로 시작해야 합니다. 현재 설정된 값: '{api_key[:10]}...'")
        
    if not sender_email or sender_email == "onboarding@resend.dev" and enable_real_send_str == "true":
        # Allowing onboarding@resend.dev but warn or check if it's default
        pass
        
    if not sender_email or sender_email == "your_email@example.com":
        errors.append("- [SENDER_EMAIL 오류]: 보내는 사람의 실제 이메일 주소를 기입해주세요.")
    elif not validate_email(sender_email):
        errors.append(f"- [SENDER_EMAIL 오류]: 올바른 이메일 형식이 아닙니다. 현재 값: '{sender_email}'")
        
    if not receiver_email or receiver_email == "your_email@example.com":
        errors.append("- [RECEIVER_EMAIL 오류]: 받는 사람의 실제 이메일 주소를 기입해주세요.")
    elif not validate_email(receiver_email):
        errors.append(f"- [RECEIVER_EMAIL 오류]: 올바른 이메일 형식이 아닙니다. 현재 값: '{receiver_email}'")
        
    if enable_real_send_str != "true":
        errors.append("- [ENABLE_REAL_EMAIL_SEND 경고]: 값이 'true'가 아닙니다. 실제 이메일을 발송하려면 'true'로 변경해야 합니다.")
        
    # Output check result
    if errors:
        print("\n❌ 검증 실패: 아래 설정 오류를 먼저 수정해야 발송을 진행할 수 있습니다.\n")
        for err in errors:
            print(err)
        print("\n💡 해결 방법:")
        print("1. 폴더 안에 있는 '.env' 파일을 메모장이나 에디터로 엽니다.")
        print("2. 위 오류에 맞게 알맞은 실제 정보로 수정 후 저장해 주세요.")
        print("==================================================")
        sys.exit(1)
        
    print("\n✅ 검증 성공: 모든 설정값이 올바르게 입력되었습니다!")
    print(f"- 발신 예정 주소: {sender_email}")
    print(f"- 수신 예정 주소: {receiver_email}")
    print("- 발송 모드: 실제 발송 활성화 (ENABLE_REAL_EMAIL_SEND=true)")
    print("==================================================")
    sys.exit(0)

if __name__ == "__main__":
    main()
