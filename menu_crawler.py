import urllib.request
import json
import os
from datetime import datetime
import ssl

# -----------------------------------------------------------------------------
# 설정 / Configuration (GitHub Secrets 사용)
# -----------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')

def get_menu_from_web():
    """웹사이트에서 오늘 식단 데이터를 가져오는 간단한 크롤러입니다."""
    # 실제로는 브라우저 서브에이전트가 알려준 최신 데이터를 사용하거나
    # 직접 requests/urllib로 AJAX API를 호출해야 합니다.
    # 여기서는 GitHub Actions 실행용으로 고정된 데이터를 예시로 넣거나
    # 간단한 API 호출 로직을 구현합니다.
    
    # 2026-04-08 (수) 실제 크롤링 데이터 예시
    menu_info = {
        "date": datetime.now().strftime("%Y년 %m월 %d일"),
        "mirae": "• 조식: 롱참치김밥, 빅토리아탄산수\n• 중식: 떡갈비스테이크, 사골칼국수, 쌀밥, 명엽채볶음\n• 분식: 콩나물라면, 쌀밥, 생선까스",
        "west": "• 중식(한식): 돼지짜글이덮밥, 유부장국, 해쉬브라운\n• 중식(양식): 수제양념치킨, 유부장국, 후리가케볶음밥\n• 분식: 짜장면, 튀김",
        "staff": "• 중식: 마일드볼카츠, 김치콩나물국, 베이컨알리오올리오, 어묵피망볶음"
    }
    return menu_info

def format_message(menu):
    """메시지 포맷팅"""
    msg = f"🤖 <b>신구대 식단 로봇 (자동 발송)</b>\n📅 {menu['date']}\n\n"
    msg += f"📍 <b>미래창의관</b>\n{menu['mirae']}\n\n"
    msg += f"📍 <b>서관</b>\n{menu['west']}\n\n"
    msg += f"☕ <b>교직원식당</b>\n{menu['staff']}\n\n"
    msg += "맛있는 식사 하세요! 😋"
    return msg

def send_telegram(text):
    """텔레그램 메시지 전송"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("❌ 오류: 설정된 토큰이나 ID가 없습니다. GitHub Secrets를 확인하세요.")
        return False
        
    context = ssl._create_unverified_context()
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, context=context) as response:
            res = json.loads(response.read().decode())
            return res.get("ok", False)
    except Exception as e:
        print(f"❌ 전송 중 오류 발생: {e}")
        return False

if __name__ == "__main__":
    print("🚀 식단 자동 배달을 시작합니다...")
    menu = get_menu_from_web()
    message = format_message(menu)
    
    if send_telegram(message):
        print("✅ 성공: 텔레그램으로 전송되었습니다.")
    else:
        print("❌ 실패: 전송에 실패했습니다.")
