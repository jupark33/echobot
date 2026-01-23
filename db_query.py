import time


def fake_db_query(env_value, id_value):
    # DB 조회 시뮬레이션 (10초 소요)
    time.sleep(10)
    return f"env={env_value} id={id_value}"