import requests
import json

# Define the input
payload = {    
    "file":"/home/thalavai-manikandan/Desktop/gorse/catagory_rec/img/self.mp4",
    "text":"this is Thalavai Manikandan from ChainScript"
    }

# Send the POST request to the Flask API
response = requests.post("http://127.0.0.1:5001/analyze", json=payload)

# Check and print response
if response.status_code == 200:
    print("✅ Response from server:")
    print(json.dumps(response.json(), indent=4))
else:
    print(f"❌ Error: {response.status_code}")
    print(response.text)