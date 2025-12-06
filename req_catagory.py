import requests
import json

# Input sentence to test
sentence = "A group of people are hiking through a dense forest, surrounded by tall trees and the sounds of nature."
# Headers and payload
headers = {"Content-Type": "application/json"}
payload = {"sentence": sentence}

# API endpoint
url = "http://127.0.0.1:5000/analyze"

# Send POST request
response = requests.post(url, headers=headers, data=json.dumps(payload))

# Handle response
if response.ok:
    result = response.json()

    print("✅ Final Tag Extraction Result\n")

    print("📌 Original Sentence:")
    print(result.get("original_sentence", ""), "\n")

    print("🛠️ Spell-Corrected for spaCy:")
    print(result.get("corrected_for_spacy", ""), "\n")

    print("🎯 Core Categories (from LLaMA):")
    for tag in result.get("core_categories", []):
        print(f" - {tag}")

    print("\n🔍 Important spaCy Keywords (filtered):")
    for tag in result.get("spaCy_keywords", []):
        print(f" - {tag}")

    print("\n🏷️ Final Tags (max 9, merged):")
    for tag in result.get("final_tags", []):
        print(f" - {tag}")

else:
    print("❌ Error:", response.status_code)
    print(response.text)