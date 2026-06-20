import os
import json
import base64
import time
import requests

THINGWORX_URL = "http://20.193.158.125:8080/Thingworx"
APP_KEY = "c0f1c7e2-f431-409e-a118-9fe1ce9ade81"

REPOSITORY_NAME = "FileRepo"
REPO_FOLDER = "Reports"
LOCAL_FOLDER = r"C:\Users\ALIEN\Desktop\IMAGE"

TRACK_FILE = r"C:\Users\ALIEN\Desktop\uploaded_files.json"

headers = {
    "appKey": APP_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json"
}

url = f"{THINGWORX_URL}/Things/{REPOSITORY_NAME}/Services/SaveBinary"

# Load uploaded history
if os.path.exists(TRACK_FILE):
    with open(TRACK_FILE, "r") as f:
        uploaded_set = set(json.load(f))
else:
    uploaded_set = set()

print("Already Uploaded:", len(uploaded_set))

for filename in os.listdir(LOCAL_FOLDER):

    file_path = os.path.join(LOCAL_FOLDER, filename)

    if not os.path.isfile(file_path):
        continue

    # Skip old files
    if filename in uploaded_set:
        print(f"Skipping (already uploaded): {filename}")
        continue

    print(f"ACTUALLY UPLOADING: {filename}")

    try:
        with open(file_path, "rb") as f:
            encoded_content = base64.b64encode(f.read()).decode("utf-8")

        payload = {
            "path": f"{REPO_FOLDER}/{filename}",
            "content": encoded_content
        }

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=120
        )

        print("Status Code:", response.status_code)

        if response.status_code in [200, 201]:

            uploaded_set.add(filename)

            with open(TRACK_FILE, "w") as f:
                json.dump(sorted(list(uploaded_set)), f, indent=4)

            print(f"Uploaded Successfully: {filename}")

        else:
            print("Upload Failed")
            print(response.text)

        time.sleep(1)

    except Exception as e:
        print(f"Error uploading {filename}: {e}")

print("Completed")