import threading
import queue
import re
import os
import sys
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
from utils import is_already_running, timestamp
from process import process_query

# .env 파일에서 토큰 읽기
load_dotenv()
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]

# App 초기화
app = App(token=SLACK_BOT_TOKEN)

# 대기열 관리용 큐
task_queue = queue.Queue()


''' 순서 보장 실행 결과
 1 54:42 ~ 54:53
 2 54:44 ~ 55:03
 3 54:45 ~ 55:14
 4 54:47 ~ 55:24
 5 54:48 ~ 55:34
'''

def worker():
    """대기열에서 작업을 꺼내 순서대로 실행 (한 번에 하나씩만)"""
    while True:
        say, env_value, id_value, channel_id, slack_th = task_queue.get()
        try:
            # 순서 보장: 큐에서 꺼낸 순서대로 실행
            process_query(say, env_value, id_value, channel_id, slack_th)
        finally:
            task_queue.task_done()


# 단일 워커 스레드만 실행
threading.Thread(target=worker, daemon=True).start()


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

        # 큐에 작업 추가
        task_queue.put((say, env_value, id_value, channel_id, slack_th))

        # 현재 큐 길이 확인 → 몇 번째 대기자인지 알려줌
        position = task_queue.qsize()
        if position > 0:
            say(
                channel=channel_id,
                text=f"⌛ 현재 {position}번째 대기 중입니다.",
                thread_ts=slack_th["ts"]
            )
    else:
        say(channel=channel_id, text="⚠️ 올바른 형식이 아닙니다.")


# 소켓 모드 실행
if __name__ == "__main__":
    if is_already_running():
        print("⚠️ main.py가 이미 실행 중입니다. 중복 실행을 차단합니다.")
        sys.exit(1)
    else:
        print("✅ main.py 실행 시작")
        handler = SocketModeHandler(app, SLACK_APP_TOKEN)
        handler.start()
