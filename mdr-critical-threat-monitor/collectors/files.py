import time, json
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from core.notify import notify_user
from core.queue import push_signal
import logging
from watchdog.observers.polling import PollingObserver
from pathlib import Path


logger = logging.getLogger(__name__)


# cfg = json.load(open("config.json"))
CONFIG_PATH = Path(__file__).parent.parent / "config.json"


class Handler(FileSystemEventHandler):
    def on_modified(self, e):
        if not e.is_directory:
            notify_user(f"File modified: {e.src_path}")
            cfg = json.load(open(CONFIG_PATH))
            push_signal(cfg["queue_db"], {"type":"FILE","path":e.src_path})

# def start_file_integrity_monitor(path_to_watch):
#     try:
#         obs = Observer()
#         obs.schedule(Handler(), path=path_to_watch, recursive=True)
#         obs.start()
#     except PermissionError as e:
#         logger.warning("Permission denied watching %s: %s. Falling back to polling observer.", path_to_watch, e)
#         try:
#             obs = PollingObserver()
#             obs.schedule(Handler(), path=path_to_watch, recursive=True)
#             obs.start()
#         except Exception as e2:
#             logger.error("Polling observer failed for %s: %s. File monitor disabled for this path.", path_to_watch, e2)
#             return
#     except Exception as e:
#         logger.exception("Failed to start file monitor for %s: %s", path_to_watch, e)
#         return


def start_file_integrity_monitor(path_to_watch: str | None = None):
    """
    Start file integrity monitor for path_to_watch.
    If path_to_watch is None, try to read from config.json, else use user home folder.
    Function is defensive: catches exceptions so thread won't abort the whole app.
    """
    try:
        # resolve default watch path
        if not path_to_watch:
            try:
                cfg = json.load(open(CONFIG_PATH))
                path_to_watch = cfg.get("paths", {}).get("watch_path")
            except Exception:
                path_to_watch = None
        if not path_to_watch:
            path_to_watch = str(Path.home())

        path_to_watch = str(path_to_watch)
        logger.info("Starting file integrity monitor on %s", path_to_watch)

        try:
            obs = Observer()
            obs.schedule(Handler(), path=path_to_watch, recursive=True)
            obs.start()
        except PermissionError as e:
            logger.warning("Permission denied for Observer on %s: %s. Falling back to PollingObserver.", path_to_watch, e)
            try:
                obs = PollingObserver()
                obs.schedule(Handler(), path=path_to_watch, recursive=True)
                obs.start()

            except Exception as e2:
                    logger.error("PollingObserver failed for %s: %s. File monitor disabled for this path.", path_to_watch, e2)
                    return

            # keep thread alive; guard against unexpected exceptions in handlers
            try:
                while True:
                    time.sleep(1)
            finally:
                try:
                    obs.stop()
                    obs.join(timeout=2)
                except Exception:
                    pass

    except Exception as e:
        # ensure thread does not propagate unhandled exceptions
        logger.exception("File integrity monitor thread failed: %s", e)
        return
