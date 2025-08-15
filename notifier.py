import os, smtplib, ssl
from dotenv import load_dotenv

# .env'yi otomatik yükle (notifier'ı tek başına test ettiğinde de çalışsın)
load_dotenv()

def _mask(s, keep=3):
    if not s:
        return ""
    return s[:keep] + "…" if len(s) > keep else "…"

def send_email(subject, body):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    pwd  = os.getenv("SMTP_PASS")
    from_addr = os.getenv("ALERT_FROM", user)
    to_addr = os.getenv("ALERT_TO")

    # Hızlı doğrulama
    if not all([host, port, user, pwd, from_addr, to_addr]):
        print("[MAIL] eksik ayar; gönderilmeyecek.")
        print(f"[MAIL] HOST={host} PORT={port} USER={user} FROM={from_addr} TO={to_addr} PASS_SET={'YES' if bool(pwd) else 'NO'}")
        return False

    try:
        msg = f"Subject: {subject}\r\nFrom: {from_addr}\r\nTo: {to_addr}\r\n\r\n{body}"
        with smtplib.SMTP(host, port) as s:
            s.starttls(context=ssl.create_default_context())
            s.login(user, pwd)
            s.sendmail(from_addr, [to_addr], msg.encode("utf-8"))
        print("[MAIL] gönderildi.")
        return True
    except Exception as e:
        print(f"[MAIL] gönderilemedi: {e}")
        return False
