from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os
import re
import sys
from queue import Queue
import threading
import time

from utils import is_already_running
from utils import timestamp
from db_query import fake_db_query

# .env 파일에서 토큰 읽기
load_dotenv()
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]
print(f'SLACK_BOT_TOKEN : {SLACK_BOT_TOKEN}')
print(f'SLACK_APP_TOKEN : {SLACK_APP_TOKEN}')

# App 초기화
app = App(token=SLACK_BOT_TOKEN)

# 동시 처리 제한 및 대기열
MAX_CONCURRENT = 3
current_running = 0
queue = Queue()
lock = threading.Lock()


def process_query(env_value, id_value, channel_id, thread_ts, from_queue=False):
    global current_running
    with lock:
        current_running += 1

    try:
        # 실행 시작 알림
        if from_queue:
            app.client.chat_postMessage(
                channel=channel_id,
                text=f"[{timestamp()}] 대기열에서 실행 시작: env={env_value} id={id_value}",
                thread_ts=thread_ts
            )
        else:
            app.client.chat_postMessage(
                channel=channel_id,
                text=f"[{timestamp()}] 요청 실행 시작: env={env_value} id={id_value}",
                thread_ts=thread_ts
            )

        # 실제 처리
        result = fake_db_query(env_value, id_value)

        # 결과 출력
        app.client.chat_postMessage(
            channel=channel_id,
            text=f"[{timestamp()}] 결과: {result}",
            thread_ts=thread_ts
        )
    finally:
        with lock:
            current_running -= 1
            # 처리 끝나면 대기열 확인
            if not queue.empty():
                next_env, next_id, next_channel, next_thread_ts = queue.get()
                threading.Thread(
                    target=process_query,
                    args=(next_env, next_id, next_channel, next_thread_ts, True)
                ).start()


# /echo 명령어 처리
@app.command("/echo")
def handle_echo(ack, say, command):
    ack()
    text = command.get("text")
    thread_ts = command.get("ts")
    channel_id = command.get("channel_id")

    match = re.search(r"result\s+(test|prod)\s+id=(\d+)", text)
    if match:
        env_value = match.group(1)
        id_value = match.group(2)
        say(channel=command["channel_id"], text=f"env={env_value} id={id_value}", thread_ts=thread_ts)

        with lock:
            if current_running >= MAX_CONCURRENT:
                queue.put((env_value, id_value, channel_id, thread_ts))
                waiting_count = queue.qsize()
                app.client.chat_postMessage(
                    channel=channel_id,
                    text=f"[{timestamp()}] 현재 처리 중인 요청이 많습니다. 대기 인원: {waiting_count}명",
                    thread_ts=thread_ts
                )
            else:
                threading.Thread(
                    target=process_query,
                    args=(env_value, id_value, channel_id, thread_ts, False)
                ).start()
    else:
        say(channel=command["channel_id"], text="⚠️ 올바른 형식이 아닙니다.", thread_ts=thread_ts)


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
