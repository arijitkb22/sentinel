# from win10toast import ToastNotifier
# toast = ToastNotifier()

# def notify_user(msg):
#     toast.show_toast("Critical Threat Monitor", msg, duration=3, threaded=True)



# ...existing code...
import logging, time, os
logger = logging.getLogger(__name__)

try:
    from win10toast import ToastNotifier
except Exception:
    ToastNotifier = None

_last_notify = 0.0
_notify_interval = 1.5  # seconds

def _safe_show_toast(title, msg, duration=3):
    try:
        tn = ToastNotifier()
        # Use synchronous call to avoid background-thread message pump issues
        tn.show_toast(title, msg, duration=duration, threaded=False)
        return True
    except Exception:
        logger.exception("Toast failed")
        return False

def notify_user(msg: str):
    global _last_notify
    now = time.time()
    if now - _last_notify < _notify_interval:
        return
    _last_notify = now

    # Only attempt Windows toast when available and likely interactive session
    if os.name == "nt" and ToastNotifier is not None and os.environ.get("SESSIONNAME", "").lower() != "services":
        if _safe_show_toast("Critical Threat Monitor", msg):
            return

    # Fallback
    logger.info("Notification: %s", msg)
# ...existing code...