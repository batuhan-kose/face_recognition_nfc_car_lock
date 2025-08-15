import cv2, json, os

MODEL = "image_compare/trainer.yml"
LABELS = "image_compare/labels.txt"
TEST_IMG = "image_compare/test/test.jpg"
OUT_JSON = "image_compare/result.json"
ALLOWED_PATH = "image_compare/allowed_names.json"
THRESH = 60.0

def prep(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
    g = cv2.equalizeHist(g)
    g = cv2.resize(g, (200, 200))
    return g

if not (os.path.exists(MODEL) and os.path.exists(LABELS)):
    with open(OUT_JSON, "w") as f:
        json.dump({"match": False, "distance": 999.0, "name": None, "reason": "no_model"}, f)
    raise SystemExit

img = cv2.imread(TEST_IMG)
if img is None:
    with open(OUT_JSON, "w") as f:
        json.dump({"match": False, "distance": 999.0, "name": None, "reason": "no_test"}, f)
    raise SystemExit

img = prep(img)

labels = {}
with open(LABELS) as f:
    for line in f:
        idx, name = line.strip().split(",")
        labels[int(idx)] = name

allowed = None
if os.path.exists(ALLOWED_PATH):
    try:
        with open(ALLOWED_PATH) as f:
            allowed = set(a.strip().lower() for a in (json.load(f).get("allowed") or []))
    except:
        allowed = None

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL)

id_, conf = recognizer.predict(img)
pred_name = labels.get(id_)

pass_thresh = conf < THRESH
pass_allow = True if allowed is None else (pred_name in allowed)
match = bool(pass_thresh and pass_allow)

out = {
    "match": match,
    "distance": float(conf),
    "name": (pred_name if match else None),
    "raw_name": pred_name,
    "pass_thresh": pass_thresh,
    "pass_allow": pass_allow
}

with open(OUT_JSON, "w") as f:
    json.dump(out, f)
