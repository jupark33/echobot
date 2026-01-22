from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os
import re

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
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    handler.start()

'''
import os
import re
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]   # xoxb-...
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]   # xapp-...

app = App(token=SLACK_BOT_TOKEN)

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

if __name__ == "__main__":
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    handler.start()


'''