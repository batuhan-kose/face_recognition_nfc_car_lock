import cv2, os, json
from collections import deque
from access_controller import run_once

face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

def detect_faces(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_classifier.detectMultiScale(gray, 1.1, 4, minSize=(80, 80))
    if len(faces) == 0:
        return img, None
    x, y, w, h = max(faces, key=lambda r: r[2]*r[3])
    cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)
    return img, img[y:y+h, x:x+w]

history = deque(maxlen=5)
pos_name = None
pos_streak = 0
consecutive_fail_attempts = 0
terminate = False

# Tek seferlik anons ve NFC akışı için kilitler
awaiting_card = False
announced_face = False

def decide():
    global pos_name, pos_streak
    if not history:
        return None
    last = history[-1]
    if last[0] is True:
        if pos_name == last[1]:
            pos_streak += 1
        else:
            pos_name = last[1]
            pos_streak = 1
        if pos_streak >= 2:
            pos_name = None
            pos_streak = 0
            history.clear()
            return "FACE"
    else:
        pos_name = None
        pos_streak = 0
        if len(history) >= 3 and all(m is False for (m, _) in list(history)[-3:]):
            history.clear()
            return "UNAUTH"
    return None

cap = cv2.VideoCapture(0)

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame, roi_bgr = detect_faces(frame)

    if roi_bgr is not None and not awaiting_card:
        os.makedirs("image_compare/test", exist_ok=True)
        cv2.imwrite("image_compare/test/test.jpg", roi_bgr)
        os.system("python image_compare/image_matcher.py")
        try:
            with open("image_compare/result.json") as f:
                res = json.load(f)
            dist = float(res.get("distance", 999))
            raw_name = res.get("raw_name")
            hard_ok = dist <= 62.0
            is_positive = bool(res.get("match", False) and hard_ok)
            history.append((is_positive, raw_name))

            decision = decide()
            if decision and not awaiting_card:
                if decision == "FACE":
                    awaiting_card = True
                    if not announced_face:
                        print("Yüz onaylandı! Lütfen kartı okutun.")
                        announced_face = True
                result = run_once()
                if result == "AUTHORIZED":
                    print("==> Giriş BAŞARILI. Program sonlandırılıyor.")
                    terminate = True
                else:
                    consecutive_fail_attempts += 1
                    print(f"==> Giriş BAŞARISIZ (deneme sayısı: {consecutive_fail_attempts})")
                    if consecutive_fail_attempts >= 3:
                        print("==> 3 ardışık başarısız deneme. Program sonlandırılıyor.")
                        terminate = True
                awaiting_card = False
                announced_face = False
                if terminate:
                    break
        except:
            pass

    cv2.imshow("Video Face Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    if terminate:
        break

cap.release()
cv2.destroyAllWindows()
