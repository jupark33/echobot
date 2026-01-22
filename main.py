from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os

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
    ack()  # Slack에 명령 수신 확인
    text = command.get("text")  # 사용자가 입력한 값
    respond(f"{text}")  # 그대로 출력


# 소켓 모드 실행
if __name__ == "__main__":
    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    handler.start()
