from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
import os
import re
import sys
import threading
import time
from datetime import datetime
from queue import Queue
from utils import is_already_running

# .env 파일에서 토큰 읽기
load_dotenv()
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = os.environ["SLACK_APP_TOKEN"]

print(f'SLACK_BOT_TOKEN : {SLACK_BOT_TOKEN}')
print(f'SLACK_APP_TOKEN : {SLACK_APP_TOKEN}')

# App 초기화 (동기 버전)
app = App(token=SLACK_BOT_TOKEN)

# 동시 처리 제한 및 대기열
MAX_CONCURRENT = 3
current_running = 0
queue = Queue()
lock = threading.Lock()

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def fake_db_query(env_value, id_value):
    # DB 조회 시뮬레이션 (10초 소요)
    time.sleep(10)
    return f"env={env_value} id={id_value}"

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

@app.command("/echo")
def handle_echo(ack, respond, command):
    ack()
    text = command.get("text")
    channel_id = command.get("channel_id")
    channel_nm = command.get("channel_name")
    thread_ts = command.get("ts")
    print(f'channel_id : {channel_id}')
    print(f'channel_nm : {channel_nm}')

    match = re.search(r"result\s+(test|prod)\s+id=(\d+)", text)
    if match:
        env_value = match.group(1)
        id_value = match.group(2)

        # 요청 접수 메시지 (스레드에 출력)
        app.client.chat_postMessage(
            channel=channel_id,
            text=f"[{timestamp()}] 요청 접수됨: env={env_value} id={id_value}",
            thread_ts=thread_ts
        )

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
        app.client.chat_postMessage(
            channel=channel_id,
            text="⚠️ 올바른 형식이 아닙니다. 예: /echo result test id=123 또는 /echo result prod id=123",
            thread_ts=thread_ts
        )

# 소켓 모드 실행
if __name__ == "__main__":
    if is_already_running():
        print("⚠️ main.py가 이미 실행 중입니다. 중복 실행을 차단합니다.")
        sys.exit(1)
    else:
        print("✅ main.py 실행 시작")
        handler = SocketModeHandler(app, SLACK_APP_TOKEN)
        handler.start()
