import os, csv, json
from datetime import datetime

LOG_PATH = os.getenv("LOG_PATH", "logs/access_log.csv")
STATE_PATH = os.getenv("STATE_PATH", "state.json")

def _ensure_header():
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    if not os.path.exists(LOG_PATH) or os.path.getsize(LOG_PATH) == 0:
        with open(LOG_PATH, "w", newline="") as f:
            csv.writer(f).writerow(["ts","face_match","uid","status","msg"])

def log_attempt(face_match, uid, status, msg):
    _ensure_header()
    with open(LOG_PATH, "a", newline="") as f:
        csv.writer(f).writerow([datetime.now().isoformat(timespec="seconds"), face_match, uid, status, msg])

def load_state():
    if not os.path.exists(STATE_PATH):
        return {"fail_count":0}
    try:
        with open(STATE_PATH) as f:
            return json.load(f)
    except:
        return {"fail_count":0}

def save_state(s):
    with open(STATE_PATH, "w") as f:
        json.dump(s, f)
