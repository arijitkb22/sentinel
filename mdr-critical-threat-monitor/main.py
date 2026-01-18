import threading, time, json
from core.queue import init_queue
from core.sender import relay_queue
from collectors.eventlog import start_event_log_collection
from collectors.files import start_file_integrity_monitor
from collectors.network import start_network_monitor

cfg = json.load(open("config.json"))
init_queue(cfg["queue_db"])

if cfg["modules"]["event_log"]:
    threading.Thread(target=start_event_log_collection, daemon=True).start()
if cfg["modules"]["file_integrity"]:
    threading.Thread(target=start_file_integrity_monitor, daemon=True).start()
if cfg["modules"]["network_monitor"]:
    threading.Thread(target=start_network_monitor, daemon=True).start()

threading.Thread(target=relay_queue, daemon=True).start()

while True:
    time.sleep(10)
