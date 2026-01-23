import psutil
import os
from datetime import datetime


def is_already_running():
    current_pid = os.getpid()
    current_name = os.path.basename(__file__)

    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['pid'] != current_pid:
                cmdline = proc.info['cmdline']
                if cmdline and "main.py" in cmdline:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")