from db_query import fake_db_query
from utils import timestamp


def process_query(say, env_value, id_value, channel_id, slack_th):
    print(f'요청 시작')

    # 실제 처리
    result = fake_db_query(env_value, id_value)

    say(channel=channel_id, text=f"[{timestamp()}] 결과: {result}", thread_ts=slack_th["ts"])


