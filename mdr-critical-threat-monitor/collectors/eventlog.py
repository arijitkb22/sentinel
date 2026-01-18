import json
import win32evtlog, time
from core.notify import notify_user
from core.queue import push_signal
import pywintypes

cfg = json.load(open("config.json"))

failed = []

def start_event_log_collection():
    try:
        hand = win32evtlog.OpenEventLog("localhost", "Security")
        flags = win32evtlog.EVENTLOG_FORWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ

        while True:
            evs = win32evtlog.ReadEventLog(hand, flags, 0)
            for e in evs or []:
                txt = " ".join(e.StringInserts or []).lower()
                if "failed logon" in txt:
                    failed.append(time.time())

            now = time.time()
            while failed and now - failed[0] > 30:
                failed.pop(0)

            if len(failed) >= cfg["thresholds"]["failed_login"]:
                alert = {"type":"RULE","rule":"BRUTE_FORCE","count":len(failed)}
                notify_user("Possible brute-force attack detected!")
                push_signal(cfg["queue_db"], alert)
                failed.clear()

            time.sleep(1)
    except pywintypes.error as e:
        notify_user(f"Event Log collection error: {e}")
