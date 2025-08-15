import os, re, time, json, serial
from serial.tools import list_ports
from dotenv import load_dotenv
from logger import log_attempt, load_state, save_state
from notifier import send_email

load_dotenv()

PORT = os.getenv("SERIAL_PORT", "/dev/cu.usbserial-110")
BAUD = int(os.getenv("SERIAL_BAUD", "9600"))
THRESH = int(os.getenv("FAIL_THRESHOLD", "3"))
RESULT_PATH = os.getenv("FACE_RESULT_PATH", "image_compare/result.json")

def read_face_result():
    try:
        with open(RESULT_PATH) as f:
            d = json.load(f)
        return bool(d.get("match", False))
    except:
        return False

def parse_uid(lines):
    uid = ""
    for line in lines:
        m = re.search(r"^UID:([0-9A-Fa-f][0-9A-Fa-f]?(?:\s[0-9A-Fa-f][0-9A-Fa-f]?){0,})$", line)
        if m:
            uid = m.group(1).strip().upper()
    return uid

def open_serial():
    candidates = [PORT]
    discovered = [p.device for p in list_ports.comports()]
    discovered_sorted = sorted(discovered, key=lambda d: ("/cu." not in d, d))
    for dev in discovered_sorted:
        if any(k in dev for k in ("usbserial", "usbmodem")):
            candidates.append(dev)
    candidates += ["/dev/cu.usbserial-110", "/dev/tty.usbserial-110"]
    tried = []
    for dev in dict.fromkeys(candidates):
        try:
            s = serial.Serial(dev, BAUD, timeout=1)
            time.sleep(2)
            return s
        except Exception as e:
            tried.append(f"{dev} -> {e}")
    raise RuntimeError("Seri port açılamadı.\n" + "\n".join(tried))

def run_once():
    face_ok = read_face_result()
    cmd = "face" if face_ok else "unauthorized"
    ser = open_serial()
    try:
        ser.write((cmd + "\n").encode())
        lines = []
        t0 = time.time()
        while time.time() - t0 < 20:
            line = ser.readline().decode(errors="ignore").strip()
            if line:
                lines.append(line)
                print(line)
    finally:
        ser.close()
    uid = parse_uid(lines)
    status = "UNKNOWN"
    msg = " ".join(lines[-3:]) if lines else ""
    if any(("Kilit açıldı" in x) or ("AUTHORIZED" in x) for x in lines):
        status = "AUTHORIZED"
    elif any(("Yetkisiz" in x) or ("UNAUTHORIZED" in x) for x in lines):
        status = "UNAUTHORIZED"
    elif not face_ok:
        status = "UNAUTHORIZED"
    log_attempt(face_ok, uid, status, msg)
    s = load_state()
    if status == "AUTHORIZED":
        s["fail_count"] = 0
    else:
        s["fail_count"] = int(s.get("fail_count", 0)) + 1
        if status == "UNAUTHORIZED" and s["fail_count"] >= THRESH:
            subj = "Erişim Uyarısı: Art arda başarısız giriş"
            body = f"Son durum: {s['fail_count']} ardışık başarısız deneme.\nUID: {uid}\nMesaj: {msg}\n"
            ok = send_email(subj, body)
            if not ok:
                print("[MAIL] uyarı gönderilemedi.")
            s["fail_count"] = 0
    save_state(s)
    return status
