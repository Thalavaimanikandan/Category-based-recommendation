from flask import Flask, request, jsonify
from detoxify import Detoxify
from textblob import TextBlob
from transformers import pipeline
from PIL import Image
import os
import cv2
import numpy as np

app = Flask(__name__)

IMG_FOLDER = "img"
model = Detoxify('original')
classifier = pipeline("image-classification", model="falconsai/nsfw_image_detection")

THRESHOLDS = {
    "toxicity": 0.8,
    "severe_toxicity": 0.6,
    "obscene": 0.5,
    "threat": 0.4,
    "insult": 0.65,
    "identity_attack": 0.5,
}

def spell_check(text):
    blob = TextBlob(text)
    return str(blob.correct())

def evaluate_toxicity(scores):
    violations = []
    for label, score in scores.items():
        if score > THRESHOLDS.get(label, 1.0):
            violations.append({"label": label, "score": round(float(score), 4)})
    return ("Not Safe" if violations else "Safe", violations)

def analyze_text(text):
    corrected = spell_check(text)
    scores = model.predict(corrected)
    status, _ = evaluate_toxicity(scores)
    return status

def analyze_file(file_name):
    file_path = os.path.join(IMG_FOLDER, file_name)

    if not os.path.exists(file_path):
        return {"error": "File does not exist."}, 404

    try:
        if file_name.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
            cap = cv2.VideoCapture(file_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            nsfw_detected = False

            for i in range(0, total_frames, 30):
                cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = cap.read()
                if not ret:
                    continue
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb)
                results = classifier(pil_img)
                nsfw_score = next((x["score"] for x in results if x["label"].lower() == "nsfw"), 0.0)
                if nsfw_score > 0.5:
                    nsfw_detected = True
                    break

            cap.release()
            return "Not Safe" if nsfw_detected else "Safe"

        elif file_name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            img = Image.open(file_path).convert("RGB")
            results = classifier(img)
            nsfw_score = next((x["score"] for x in results if x["label"].lower() == "nsfw"), 0.0)
            return "Not Safe" if nsfw_score > 0.5 else "Safe"

        else:
            return {"error": "Unsupported file type."}, 400

    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    text = data.get("text")
    file_name = data.get("file")

    if not text and not file_name:
        return jsonify({"error": "No input provided."}), 400

    result = {}

    if text:
        try:
            result["text"] = analyze_text(text)
        except Exception as e:
            result["text"] = f"Error: {str(e)}"

    if file_name:
        file_result = analyze_file(file_name)
        if isinstance(file_result, tuple):
            result["image/video"] = file_result[0].get("error", "Unknown error")
            return jsonify(result), file_result[1]
        else:
            result["image/video"] = file_result

    return jsonify(result)

if __name__ == "__main__":
       app.run(host="127.0.0.1", port=5001, debug=True)