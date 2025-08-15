import cv2, os, numpy as np

DATA_DIR = "image_compare/train"
OUT_MODEL = "image_compare/trainer.yml"
OUT_LABELS = "image_compare/labels.txt"

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
recognizer = cv2.face.LBPHFaceRecognizer_create()

def prep(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape)==3 else img
    g = cv2.equalizeHist(g)
    g = cv2.resize(g, (200, 200))
    return g

faces, labels = [], []
label_map, next_id = {}, 0

for fname in os.listdir(DATA_DIR):
    if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
        continue
    path = os.path.join(DATA_DIR, fname)
    img = cv2.imread(path)
    if img is None:
        continue
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    dets = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(80,80))
    if len(dets) == 0:
        continue
    x, y, w, h = max(dets, key=lambda r: r[2]*r[3])
    roi = img[y:y+h, x:x+w]
    face = prep(roi)
    name = fname.split("_")[0].strip().lower()
    if name not in label_map:
        label_map[name] = next_id
        next_id += 1
    faces.append(face)
    labels.append(label_map[name])
    flip = cv2.flip(roi, 1)
    faces.append(prep(flip))
    labels.append(label_map[name])

if not faces:
    raise RuntimeError("No usable face crops in training images.")

recognizer.train(np.array(faces), np.array(labels))
recognizer.save(OUT_MODEL)

with open(OUT_LABELS, "w") as f:
    for n, i in label_map.items():
        f.write(f"{i},{n}\n")

print(f"{len(faces)} samples, persons: {label_map}")
