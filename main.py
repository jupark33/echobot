import threading

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os
import re
import sys
from utils import is_already_running, timestamp
from process import process_query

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
def handle_echo(ack, say, command):
    ack()
    text = command.get("text")
    channel_id = command["channel_id"]

    match = re.search(r"result\s+(test|prod)\s+id=(\d+)", text)
    if match:
        env_value = match.group(1)
        id_value = match.group(2)
        slack_th = say(channel=channel_id, text=f"env={env_value} id={id_value}")

        say(channel=channel_id, text=f"📅 현재 시각: {timestamp()}", thread_ts=slack_th["ts"])
        threading.Thread(
            target=process_query,
            args=(say, env_value, id_value, channel_id, slack_th)
        ).start()
    else:
        say(channel=command["channel_id"], text="⚠️ 올바른 형식이 아닙니다.")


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
'''
