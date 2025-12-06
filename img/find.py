import requests
import base64

# --- CONFIG ---
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"  # replace with your key
IMAGE_PATH = "example.jpg"               # check this image

# --- Read image and convert to base64 ---
with open(IMAGE_PATH, "rb") as f:
    img_bytes = f.read()
img_b64 = base64.b64encode(img_bytes).decode("utf-8")

# --- Prepare API request ---
url = "https://api.openai.com/v1/moderations"
headers = {
    "Authorization": f"Bearer {OPENAI_API_KEY}",
    "Content-Type": "application/json"
}
data = {
    "model": "omni-moderation-latest",
    "input": img_b64  # sending image as base64
}

# --- Send request ---
response = requests.post(url, headers=headers, json=data)
result = response.json()

# --- Check result ---
if "results" in result and len(result["results"]) > 0:
    categories = result["results"][0]["categories"]
    flagged = result["results"][0]["flagged"]
    print("Categories:", categories)
    print("Flagged as unsafe:", flagged)
else:
    print("No moderation result returned")
