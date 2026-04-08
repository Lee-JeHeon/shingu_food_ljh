import tkinter as tk
from tkinter import messagebox
import urllib.request
import json
from datetime import datetime, timedelta

import os
# -----------------------------------------------------------------------------
# 설정 / Configuration
# -----------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '8400797799:AAEdPw3DGwrd5VISq2D5HIP9wpHHDnv-Uc4')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '8677340004')

# 서버에서 가져온 식단 데이터 (크롤링 결과 캐싱)
MENU_DATA = {
    "today": {
        "date": "2026년 4월 8일 (수요일)",
        "mirae": "• 조식: 롱참치김밥, 빅토리아탄산수(자몽)\n• 중식: 떡갈비스테이크, 사골칼국수, 쌀밥, 명엽채볶음, 치커리오이무침\n• 분식: 콩나물라면, 쌀밥, 생선까스*타르타르, 단무지/배추김치",
        "west": "• 중식(한식): 돼지짜글이덮밥, 유부장국, 해쉬브라운, 메란볼어묵장조림\n• 중식(양식): 수제양념치킨, 유부장국, 후리가케볶음밥, 김치비빔국수\n• 분식: 짜장면, 튀김, 단무지",
        "staff": "• 중식: 마일드볼카츠*머스타드, 김치콩나물국, 베이컨알리오올리오, 어묵피망볶음, 시금치겉절이"
    },
    "tomorrow": {
        "date": "2026년 4월 9일 (목요일)",
        "mirae": "• 조식: 컵반(짜장덮밥), 소떡소떡, 아침햇살\n• 중식: 돈육김치볶음*온두부, 어묵뭇국, 쌀밥, 할라피뇨치즈볼카츠\n• 분식: 소시지오므라이스, 쌀밥, 어묵뭇국, 할라피뇨치즈볼카츠",
        "west": "• 중식(한식): 순대순살닭갈비, 차돌박이된장찌개, 쌀밥, 한입돈까스\n• 중식(양식): 치즈돈까스, 차돌박이된장찌개, 쌀밥, 불닭볶음면\n• 분식: 규동, 튀김, 배추김치",
        "staff": "• 중식: 소고기버섯볶음, 바지락수제비국, 떡갈비조림, 부추잡채, 계절나물"
    }
}

class ShinguMenuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏫 신구대학교 식단 알리미")
        self.root.geometry("500x700")
        self.root.configure(bg="#f0f4f7")

        # 1. 헤더
        header_frame = tk.Frame(root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        tk.Label(header_frame, text="🍱 신구대 학식 알리미", font=("Malgun Gothic", 20, "bold"), 
                 bg="#2c3e50", fg="white").pack(pady=20)

        # 2. 버튼 영역
        btn_frame = tk.Frame(root, bg="#f0f4f7")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="📅 오늘 식단 보기", font=("Malgun Gothic", 12), width=18, height=2,
                  bg="#3498db", fg="white", activebackground="#2980b9",
                  command=lambda: self.show_and_send_menu("today")).grid(row=0, column=0, padx=10)

        tk.Button(btn_frame, text="🔜 내일 식단 보기", font=("Malgun Gothic", 12), width=18, height=2,
                  bg="#e67e22", fg="white", activebackground="#d35400",
                  command=lambda: self.show_and_send_menu("tomorrow")).grid(row=0, column=1, padx=10)

        # 3. 텍스트 박스
        self.text_area = tk.Text(root, height=22, width=55, font=("Malgun Gothic", 10), 
                                bg="white", relief=tk.FLAT, padx=10, pady=10)
        self.text_area.pack(pady=10)

        # 4. 상태 메시지
        self.status_label = tk.Label(root, text="원하시는 날짜의 버튼을 눌러주세요.", 
                                     font=("Malgun Gothic", 10), bg="#f0f4f7", fg="#7f8c8d")
        self.status_label.pack(pady=10)

    def show_and_send_menu(self, day_key):
        data = MENU_DATA[day_key]
        
        # UI 업데이트
        self.text_area.delete(1.0, tk.END)
        display_text = f"📅 날짜: {data['date']}\n\n"
        display_text += "[학생식당 (미래창의관)]\n" + data['mirae'] + "\n\n"
        display_text += "[학생식당 (서관)]\n" + data['west'] + "\n\n"
        display_text += "[교직원식당]\n" + data['staff'] + "\n\n"
        display_text += "--------------------------------------\n"
        display_text += "텔레그램으로 전송 중입니다..."
        
        self.text_area.insert(tk.END, display_text)
        self.status_label.config(text="텔레그램 전송 중...", fg="#3498db")
        self.root.update()

        # 텔레그램 전송용 텍스트 포맷팅 (HTML 방식이 특수문자에 더 안전합니다)
        telegram_message = f"🏫 <b>신구대학교 {'오늘' if day_key=='today' else '내일'}의 식단</b>\n"
        telegram_message += f"📅 {data['date']}\n\n"
        telegram_message += "📍 <b>학생식당 (미래창의관)</b>\n" + data['mirae'] + "\n\n"
        telegram_message += "📍 <b>학생식당 (서관)</b>\n" + data['west'] + "\n\n"
        telegram_message += "☕ <b>교직원식당</b>\n" + data['staff'] + "\n\n"
        telegram_message += "맛있게 드세요! 😋"

        # 텔레그램 전송
        if self.send_to_telegram(telegram_message):
            self.status_label.config(text="✅ 텔레그램 전송 완료!", fg="#27ae60")
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, display_text.replace("텔레그램으로 전송 중입니다...", "텔레그램으로 전송되었습니다!"))
        else:
            self.status_label.config(text="❌ 전송 실패 (API 데이터 조절 필요)", fg="#e74c3c")


    def send_to_telegram(self, text):
        import ssl
        # SSL 인증서 검증을 건너뛰도록 설정
        context = ssl._create_unverified_context()
        
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text,
            "parse_mode": "HTML"
        }
        data_json = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=data_json, headers={'Content-Type': 'application/json'})
        
        try:
            with urllib.request.urlopen(req, context=context) as response:
                result = json.loads(response.read().decode())
                if not result.get("ok"):
                    print(f"텔레그램 응답 오류: {result.get('description')}")
                return result.get("ok", False)
        except Exception as e:
            print(f"네트워크/API 오류 발생: {e}")
            return False

if __name__ == "__main__":
    root = tk.Tk()
    app = ShinguMenuApp(root)
    root.mainloop()
