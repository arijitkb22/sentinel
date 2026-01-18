import psutil, time, json
from core.queue import push_signal
from core.notify import notify_user

cfg = json.load(open("config.json"))

def start_network_monitor():
    while True:
        for c in psutil.net_connections(kind='inet'):
            if c.status=="LISTEN" and c.laddr.port>1024:
                push_signal(cfg["queue_db"], {"type":"PORT","port":c.laddr.port})
        time.sleep(2)
