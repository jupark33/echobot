from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os
import re
import sys
from utils import is_already_running

# .env 파일에서 토큰 읽기
load_dotenv()
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
print(f'SLACK_BOT_TOKEN : {SLACK_BOT_TOKEN}')
print(f'SLACK_APP_TOKEN : {SLACK_APP_TOKEN}')

# App 초기화
app = App(token=SLACK_BOT_TOKEN)


# /echo 명령어 처리
@app.command("/echo")
def handle_echo(ack, respond, command):
    ack()
    text = command.get("text")  # 예: "result test id=123" 또는 "result prod id=123"

    # 정규식으로 env와 id 값 추출
    match = re.search(r"result\s+(test|prod)\s+id=(\d+)", text)
    if match:
        env_value = match.group(1)
        id_value = match.group(2)
        respond(f"env={env_value} id={id_value}")
    else:
        respond("⚠️ 올바른 형식이 아닙니다. 예: /echo result test id=123 또는 /echo result prod id=123")


# 소켓 모드 실행
if __name__ == "__main__":
    if is_already_running():
        print("⚠️ main.py가 이미 실행 중입니다. 중복 실행을 차단합니다.")
        sys.exit(1)
    else:
        print("✅ main.py 실행 시작")
        # 실제 프로그램 로직 작성
        handler = SocketModeHandler(app, SLACK_APP_TOKEN)
        handler.start()

'''
import psutil
import os
import sys

def is_already_running():
    current_pid = os.getpid()
    current_name = os.path.basename(__file__)

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['pid'] != current_pid:
                cmdline = proc.info['cmdline']
                if cmdline and current_name in cmdline:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

if __name__ == "__main__":
    if is_already_running():
        print("⚠️ main.py가 이미 실행 중입니다. 중복 실행을 차단합니다.")
        sys.exit(1)
    else:
        print("✅ main.py 실행 시작")
        # 여기에 실제 프로그램 로직 작성

'''
