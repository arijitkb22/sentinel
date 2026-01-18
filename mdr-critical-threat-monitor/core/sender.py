import socket, time, json
from core.queue import pop_batch, push_signal

cfg = json.load(open("config.json"))
HOST, PORT = cfg["socket"]["host"], cfg["socket"]["port"]

def relay_queue():
    while True:
        batch = pop_batch(cfg["queue_db"])
        if batch:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((HOST, PORT))
                s.send(json.dumps(batch).encode())
                s.close()
            except:
                for sig in batch:
                    push_signal(cfg["queue_db"], sig)
        time.sleep(cfg["send_interval_sec"])
